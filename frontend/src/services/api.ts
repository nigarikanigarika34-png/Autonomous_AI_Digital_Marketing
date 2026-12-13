import type {
  AnalysisJob,
  BrandPositioning,
  Business,
  BusinessDetail,
  Competitor,
  CompetitorAnalysis,
  CompetitorComparison,
  ContentCalendarItem,
  CustomerPersona,
  DashboardSummary,
  GeneratedReport,
  MarketingCampaign,
  MarketingStrategy,
  SEORecommendation,
  StrategyEvaluation,
  User,
  UserSettings,
  WebsiteAnalysis,
} from "../types";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") || "";

export class ApiError extends Error {
  status: number;
  code?: string;
  provider?: string;

  constructor(message: string, status: number, code?: string, provider?: string) {
    super(message);
    this.status = status;
    this.code = code;
    this.provider = provider;
  }
}

export function getStoredToken(): string | null {
  return localStorage.getItem("ams_token");
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem("ams_token", token);
  } else {
    localStorage.removeItem("ams_token");
  }
}

type LoadingListener = (activeCount: number) => void;

let activeActionRequests = 0;
const loadingListeners = new Set<LoadingListener>();

function notifyActionLoading(): void {
  for (const listener of loadingListeners) {
    listener(activeActionRequests);
  }
}

export function subscribeActionLoading(listener: LoadingListener): () => void {
  loadingListeners.add(listener);
  listener(activeActionRequests);
  return () => {
    loadingListeners.delete(listener);
  };
}

async function withActionLoading<T>(fn: () => Promise<T>): Promise<T> {
  activeActionRequests += 1;
  notifyActionLoading();
  try {
    return await fn();
  } finally {
    activeActionRequests = Math.max(0, activeActionRequests - 1);
    notifyActionLoading();
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const trackLoading = method !== "GET" && !path.startsWith("/auth/");

  const execute = async (): Promise<T> => {
    const token = getStoredToken();
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string> | undefined),
    };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const res = await fetch(`${API_BASE}/api${path}`, {
      ...options,
      headers,
    });

    if (!res.ok) {
      let message = `Request failed with status ${res.status}`;
      let code: string | undefined;
      let provider: string | undefined;
      try {
        const data = await res.json();
        if (typeof data.detail === "string") {
          message = data.detail;
        } else if (data.detail && typeof data.detail === "object") {
          message = data.detail.message || JSON.stringify(data.detail);
          code = data.detail.error;
          provider = data.detail.provider;
        }
      } catch {
        // ignore non-json error body
      }
      throw new ApiError(message, res.status, code, provider);
    }

    if (res.status === 204) {
      return undefined as T;
    }
    return res.json() as Promise<T>;
  };

  return trackLoading ? withActionLoading(execute) : execute();
}

export const api = {
  // Auth
  register: (body: { email: string; full_name: string; password: string; company_name?: string }) =>
    request<{ access_token: string; user: User }>("/auth/register", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  login: (body: { email: string; password: string }) =>
    request<{ access_token: string; user: User }>("/auth/login", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  getMe: () => request<User>("/auth/me"),

  // Dashboard & Jobs & Settings
  getDashboardSummary: () => request<DashboardSummary>("/dashboard/summary"),
  getJobStatus: (jobId: string) => request<AnalysisJob>(`/jobs/${jobId}`),
  listJobs: () => request<AnalysisJob[]>("/jobs"),
  getSettings: () => request<UserSettings>("/settings"),
  updateSettings: (body: Record<string, unknown>) =>
    request<UserSettings>("/settings", { method: "PUT", body: JSON.stringify(body) }),

  // Businesses
  analyzeBusiness: (body: {
    website_url: string;
    business_name?: string;
    industry_hint?: string;
    location_hint?: string;
    use_playwright?: boolean;
    run_async?: boolean;
  }) =>
    request<
      | { mode: "async"; job_id: string; status: string }
      | { mode: "sync"; business: Business; analysis: WebsiteAnalysis }
    >("/business/analyze", { method: "POST", body: JSON.stringify(body) }),
  listBusinesses: () => request<Business[]>("/business"),
  getBusinessDetail: (id: number) => request<BusinessDetail>(`/business/${id}`),
  deleteBusiness: (id: number) => request<void>(`/business/${id}`, { method: "DELETE" }),

  // Competitors
  discoverCompetitors: (body: {
    business_id: number;
    manual_urls?: string[];
    max_discover?: number;
  }) => request<Competitor[]>("/competitors/discover", { method: "POST", body: JSON.stringify(body) }),
  analyzeCompetitor: (body: {
    business_id: number;
    competitor_id?: number;
    competitor_url?: string;
    competitor_name?: string;
  }) => request<CompetitorAnalysis>("/competitors/analyze", { method: "POST", body: JSON.stringify(body) }),
  listCompetitors: (businessId: number) => request<Competitor[]>(`/competitors/${businessId}`),
  compareCompetitors: (body: { business_id: number; competitor_id: number }) =>
    request<CompetitorComparison>("/competitors/compare", { method: "POST", body: JSON.stringify(body) }),
  listComparisons: (businessId: number) =>
    request<CompetitorComparison[]>(`/competitors/${businessId}/comparisons`),

  // Strategy, Brand Positioning & Personas
  generateStrategy: (body: {
    business_id: number;
    include_brand_positioning?: boolean;
    include_personas?: boolean;
    include_platform_strategies?: boolean;
    persona_count?: number;
    run_async?: boolean;
  }) =>
    request<
      | { mode: "async"; job_id: string; status: string }
      | { mode: "sync"; strategy: MarketingStrategy }
    >("/strategy/generate", { method: "POST", body: JSON.stringify(body) }),
  getStrategy: (id: number) => request<MarketingStrategy>(`/strategy/${id}`),
  listBusinessStrategies: (businessId: number) =>
    request<MarketingStrategy[]>(`/strategy/business/${businessId}`),
  listBrandPositionings: (businessId: number) =>
    request<BrandPositioning[]>(`/strategy/business/${businessId}/brand-positioning`),
  listPersonas: (businessId: number) =>
    request<CustomerPersona[]>(`/strategy/business/${businessId}/personas`),

  // Content Calendar
  generateContentCalendar: (body: { strategy_id: number; start_date?: string; days?: number }) =>
    request<ContentCalendarItem[]>("/content-calendar/generate", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  getContentCalendar: (strategyId: number) =>
    request<ContentCalendarItem[]>(`/content-calendar/${strategyId}`),
  updateContentCalendarItem: (id: number, body: Partial<ContentCalendarItem>) =>
    request<ContentCalendarItem>(`/content-calendar/${id}`, {
      method: "PUT",
      body: JSON.stringify(body),
    }),
  regenerateContentCalendarItem: (id: number) =>
    request<ContentCalendarItem>(`/content-calendar/${id}/regenerate`, {
      method: "POST",
    }),

  // SEO
  analyzeSEO: (body: { business_id: number; focus_topics?: string[] }) =>
    request<SEORecommendation>("/seo/analyze", { method: "POST", body: JSON.stringify(body) }),
  listSEO: (businessId: number) => request<SEORecommendation[]>(`/seo/${businessId}`),

  // Campaigns
  generateCampaigns: (body: {
    strategy_id: number;
    total_budget: number;
    currency: string;
    duration?: string;
    primary_goal?: string;
  }) =>
    request<MarketingCampaign[]>("/campaign/generate", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listCampaigns: (strategyId: number) =>
    request<MarketingCampaign[]>(`/campaign/${strategyId}`),

  // Evaluation
  evaluateStrategy: (body: { strategy_id: number }) =>
    request<StrategyEvaluation>("/strategy/evaluate", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listEvaluations: (strategyId: number) =>
    request<StrategyEvaluation[]>(`/strategy/${strategyId}/evaluation`),

  // Reports
  generateReport: (body: { business_id: number; strategy_id?: number; title?: string }) =>
    request<GeneratedReport>("/reports/generate", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listReports: () => request<GeneratedReport[]>("/reports"),
  downloadReportBlob: (reportId: number, fileName: string) =>
    withActionLoading(async () => {
      const token = getStoredToken();
      const res = await fetch(`${API_BASE}/api/reports/${reportId}/download`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) {
        throw new ApiError("Failed to download PDF report.", res.status);
      }
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = fileName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    }),
};

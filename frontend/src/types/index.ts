export interface User {
  id: number;
  email: string;
  full_name: string;
  company_name?: string | null;
  is_active: boolean;
  preferred_ai_provider: string;
  preferred_model?: string | null;
  theme_preference: "light" | "dark";
  created_at: string;
}

export interface UserSettings {
  full_name: string;
  email: string;
  company_name?: string | null;
  preferred_ai_provider: string;
  preferred_model?: string | null;
  theme_preference: "light" | "dark";
  has_gemini_key: boolean;
  has_anthropic_key: boolean;
  has_openai_key: boolean;
  server_has_gemini_key: boolean;
  server_has_anthropic_key: boolean;
  server_has_openai_key: boolean;
}

export interface Business {
  id: number;
  user_id: number;
  name: string;
  website_url: string;
  industry?: string | null;
  location?: string | null;
  description?: string | null;
  created_at: string;
  updated_at: string;
}

export interface WebsiteAnalysis {
  id: number;
  business_id: number;
  normalized_url: string;
  page_title?: string | null;
  meta_description?: string | null;
  industry_detected?: string | null;
  products_services: Array<Record<string, unknown>>;
  pricing_info: Record<string, unknown>;
  brand_messaging: Record<string, unknown>;
  value_propositions: string[];
  target_customers: string[];
  site_structure: Record<string, unknown>;
  contact_info: Record<string, unknown>;
  extracted_facts: Record<string, unknown>;
  ai_assumptions: Record<string, unknown>;
  crawled_pages: Array<Record<string, unknown>>;
  created_at: string;
}

export interface BusinessDetail extends Business {
  latest_analysis?: WebsiteAnalysis | null;
  competitors_count: number;
  strategies_count: number;
}

export interface CompetitorAnalysis {
  id: number;
  competitor_id: number;
  business_id: number;
  products_services: Array<Record<string, unknown>>;
  brand_positioning: Record<string, unknown>;
  messaging_usps: string[];
  marketing_strategies: string[];
  content_seo_gaps: string[];
  competitive_advantages: string[];
  extracted_facts: Record<string, unknown>;
  ai_assumptions: Record<string, unknown>;
  created_at: string;
}

export interface Competitor {
  id: number;
  business_id: number;
  name: string;
  website_url: string;
  industry?: string | null;
  discovery_source: string;
  discovery_confidence?: number | null;
  rationale?: string | null;
  created_at: string;
  latest_analysis?: CompetitorAnalysis | null;
}

export interface CompetitorComparison {
  id: number;
  business_id: number;
  competitor_id: number;
  positioning_differences: Record<string, unknown>;
  product_service_differences: Record<string, unknown>;
  content_strategy_differences: Record<string, unknown>;
  seo_keyword_gaps: string[];
  audience_overlap: Record<string, unknown>;
  persona_differences: Record<string, unknown>;
  competitive_advantages: string[];
  weaknesses: string[];
  untapped_opportunities: string[];
  differentiated_strategy: Record<string, unknown>;
  created_at: string;
}

export interface BrandPositioning {
  id: number;
  business_id: number;
  brand_identity: Record<string, unknown>;
  positioning_statement?: string | null;
  unique_selling_propositions: string[];
  strengths: string[];
  weaknesses: string[];
  market_differentiation: string[];
  marketing_gaps: string[];
  growth_opportunities: string[];
  recommendations: string[];
  created_at: string;
}

export interface CustomerPersona {
  id: number;
  business_id: number;
  name: string;
  age_range: string;
  occupation: string;
  location: string;
  interests: string[];
  pain_points: string[];
  buying_motivations: string[];
  online_behavior: string[];
  preferred_social_platforms: string[];
  purchase_decision_factors: string[];
  communication_preferences: string[];
  is_estimated: boolean;
  estimation_basis?: string | null;
  created_at: string;
}

export interface PlatformStrategy {
  id: number;
  strategy_id: number;
  business_id: number;
  platform: string;
  marketing_objectives: string[];
  target_audience: string;
  organic_strategy: Record<string, unknown>;
  paid_strategy: Record<string, unknown>;
  content_strategy: string;
  recommended_formats: string[];
  posting_frequency: string;
  engagement_strategy: string[];
  campaign_recommendations: string[];
  kpis: string[];
  expected_outcomes_assumptions: string[];
  created_at: string;
}

export interface MarketingStrategy {
  id: number;
  business_id: number;
  title: string;
  executive_summary?: string | null;
  overall_objectives: string[];
  target_segments: string[];
  key_recommendations: string[];
  status: string;
  created_at: string;
  platform_strategies: PlatformStrategy[];
  brand_positioning?: BrandPositioning | null;
  personas: CustomerPersona[];
}

export interface ContentCalendarItem {
  id: number;
  strategy_id: number;
  business_id: number;
  day_number: number;
  scheduled_date: string;
  platform: string;
  content_theme: string;
  content_topic: string;
  content_format: string;
  caption: string;
  hashtags: string[];
  call_to_action: string;
  marketing_objective: string;
  target_audience: string;
  created_at: string;
}

export interface KeywordItem {
  keyword: string;
  search_intent: string;
  difficulty_label: string;
  search_volume_label: string;
  rationale?: string;
}

export interface SEORecommendation {
  id: number;
  business_id: number;
  primary_keywords: KeywordItem[];
  secondary_keywords: KeywordItem[];
  long_tail_keywords: KeywordItem[];
  content_topics: string[];
  blog_titles: string[];
  on_page_recommendations: string[];
  meta_suggestions: Array<{ page_type: string; meta_title: string; meta_description: string }>;
  competitor_keyword_gaps: string[];
  data_source: string;
  metrics_disclaimer: string;
  created_at: string;
}

export interface MarketingCampaign {
  id: number;
  strategy_id: number;
  business_id: number;
  campaign_name: string;
  campaign_objective: string;
  target_audience: string;
  platform: string;
  duration: string;
  total_budget: number;
  currency: string;
  recommended_budget: number;
  budget_allocation: Record<string, unknown>;
  campaign_messaging: Record<string, unknown>;
  creative_recommendations: string[];
  kpis: string[];
  measurement_plan: string[];
  budget_disclaimer: string;
  created_at: string;
}

export interface StrategyEvaluation {
  id: number;
  strategy_id: number;
  business_id: number;
  overall_score: number;
  category_scores: Record<string, number>;
  strengths: string[];
  weaknesses: string[];
  missing_elements: string[];
  improvement_suggestions: string[];
  advisory_disclaimer: string;
  created_at: string;
}

export interface GeneratedReport {
  id: number;
  business_id: number;
  strategy_id?: number | null;
  title: string;
  file_name: string;
  report_summary: Record<string, unknown>;
  created_at: string;
}

export interface AnalysisJob {
  id: string;
  business_id?: number | null;
  job_type: string;
  status: "pending" | "running" | "completed" | "failed";
  current_stage: string;
  progress_percent: number;
  logs: Array<{ timestamp: string; stage: string; message: string }>;
  result_summary: Record<string, unknown>;
  error_message?: string | null;
  created_at: string;
  updated_at: string;
}

export interface DashboardSummary {
  total_analyzed_businesses: number;
  competitors_identified: number;
  generated_strategies: number;
  content_calendar_items_count: number;
  content_calendar_progress_pct: number;
  seo_opportunities_count: number;
  average_evaluation_score?: number | null;
  recent_analyses: Array<{
    id: number;
    name: string;
    website_url: string;
    industry: string;
    updated_at: string;
  }>;
  businesses_by_industry: Array<{ industry: string; count: number }>;
  evaluation_score_history: Array<{ id: number; strategy_id: number; score: number; date: string }>;
}

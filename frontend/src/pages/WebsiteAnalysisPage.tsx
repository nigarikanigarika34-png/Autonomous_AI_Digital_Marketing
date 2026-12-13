import { useEffect, useState } from "react";
import { CheckCircle2, Globe, Info, Sparkles } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { BusinessDetail } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function WebsiteAnalysisPage() {
  const { selectedBusinessId } = useWorkspace();
  const [detail, setDetail] = useState<BusinessDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    if (!selectedBusinessId) {
      setDetail(null);
      return;
    }
    setLoading(true);
    setError(null);
    api
      .getBusinessDetail(selectedBusinessId)
      .then(setDetail)
      .catch(setError)
      .finally(() => setLoading(false));
  }, [selectedBusinessId]);

  if (!selectedBusinessId) {
    return (
      <EmptyState
        icon={<Globe className="h-6 w-6" />}
        title="No Business Selected"
        description="Analyze a business website first to inspect crawled facts, products, pricing, and brand messaging."
        actionLabel="Analyze a Website"
        actionTo="/analyze"
      />
    );
  }

  if (loading) return <div className="card-surface h-48 animate-pulse" />;
  if (error) return <ErrorAlert error={error} />;

  const analysis = detail?.latest_analysis;
  if (!analysis) {
    return (
      <EmptyState
        icon={<Globe className="h-6 w-6" />}
        title="Website Analysis Not Available"
        description="Run a fresh website analysis for this business."
        actionLabel="Run Website Analysis"
        actionTo="/analyze"
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            {detail.name} — Website Analysis Results
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            {analysis.normalized_url} • Industry: {analysis.industry_detected || detail.industry || "Unclassified"}
          </p>
        </div>
        <div className="flex gap-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
            <CheckCircle2 className="h-3.5 w-3.5" /> Extracted Facts
          </span>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800 dark:bg-amber-950 dark:text-amber-300">
            <Sparkles className="h-3.5 w-3.5" /> AI Assumptions Separated
          </span>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card-surface space-y-3 p-6">
          <h2 className="text-base font-semibold text-slate-900 dark:text-white">
            Extracted Website Metadata (Fact)
          </h2>
          <p className="text-sm">
            <span className="font-semibold">Page Title:</span>{" "}
            {analysis.page_title || "Not found on page"}
          </p>
          <p className="text-sm">
            <span className="font-semibold">Meta Description:</span>{" "}
            {analysis.meta_description || "Not found on page"}
          </p>
          <div className="pt-2">
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Crawled Pages ({analysis.crawled_pages.length})
            </p>
            <ul className="mt-2 space-y-1 text-xs text-slate-600 dark:text-slate-400">
              {analysis.crawled_pages.map((p, idx) => (
                <li key={idx} className="truncate">
                  • {String(p.url)} — {String(p.title || "Untitled")}
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="card-surface space-y-3 p-6">
          <h2 className="text-base font-semibold text-slate-900 dark:text-white">
            Value Propositions & Messaging
          </h2>
          <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-300">
            {analysis.value_propositions.map((vp, i) => (
              <li key={i}>• {vp}</li>
            ))}
          </ul>
          <div className="rounded-xl bg-slate-50 p-3 text-xs dark:bg-slate-950">
            <p className="font-semibold text-slate-700 dark:text-slate-300">
              Brand Messaging Signals
            </p>
            <pre className="mt-1 whitespace-pre-wrap font-sans text-slate-600 dark:text-slate-400">
              {JSON.stringify(analysis.brand_messaging, null, 2)}
            </pre>
          </div>
        </div>

        <div className="card-surface space-y-3 p-6">
          <h2 className="text-base font-semibold text-slate-900 dark:text-white">
            Products & Services
          </h2>
          {analysis.products_services.length === 0 ? (
            <p className="text-sm text-slate-500">No explicit products/services extracted.</p>
          ) : (
            <div className="space-y-2.5">
              {analysis.products_services.map((item, idx) => (
                <div
                  key={idx}
                  className="rounded-xl border border-slate-200 p-3 text-sm dark:border-slate-800"
                >
                  <p className="font-semibold text-slate-900 dark:text-white">
                    {String(item.name || item.title || `Offering ${idx + 1}`)}
                  </p>
                  {item.description ? (
                    <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
                      {String(item.description)}
                    </p>
                  ) : null}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card-surface space-y-3 p-6">
          <h2 className="text-base font-semibold text-slate-900 dark:text-white">
            Pricing & Public Contact Info (Facts)
          </h2>
          <div className="rounded-xl bg-slate-50 p-3 text-xs dark:bg-slate-950">
            <p className="font-semibold">Pricing Info</p>
            <pre className="mt-1 whitespace-pre-wrap font-sans text-slate-600 dark:text-slate-400">
              {JSON.stringify(analysis.pricing_info, null, 2)}
            </pre>
          </div>
          <div className="rounded-xl bg-slate-50 p-3 text-xs dark:bg-slate-950">
            <p className="font-semibold">Public Contact Info</p>
            <pre className="mt-1 whitespace-pre-wrap font-sans text-slate-600 dark:text-slate-400">
              {JSON.stringify(analysis.contact_info, null, 2)}
            </pre>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card-surface border-emerald-200 p-6 dark:border-emerald-900/60">
          <h2 className="flex items-center gap-2 text-base font-semibold text-emerald-700 dark:text-emerald-400">
            <CheckCircle2 className="h-4 w-4" /> Verified Extracted Facts
          </h2>
          <pre className="mt-3 whitespace-pre-wrap rounded-xl bg-slate-50 p-3 font-sans text-xs text-slate-700 dark:bg-slate-950 dark:text-slate-300">
            {JSON.stringify(analysis.extracted_facts, null, 2)}
          </pre>
        </div>
        <div className="card-surface border-amber-200 p-6 dark:border-amber-900/60">
          <h2 className="flex items-center gap-2 text-base font-semibold text-amber-700 dark:text-amber-400">
            <Info className="h-4 w-4" /> AI-Generated Assumptions & Target Customers
          </h2>
          <div className="mt-2 flex flex-wrap gap-2">
            {analysis.target_customers.map((tc, i) => (
              <span
                key={i}
                className="rounded-full bg-amber-100 px-2.5 py-1 text-xs font-medium text-amber-900 dark:bg-amber-950 dark:text-amber-200"
              >
                {tc}
              </span>
            ))}
          </div>
          <pre className="mt-3 whitespace-pre-wrap rounded-xl bg-slate-50 p-3 font-sans text-xs text-slate-700 dark:bg-slate-950 dark:text-slate-300">
            {JSON.stringify(analysis.ai_assumptions, null, 2)}
          </pre>
        </div>
      </div>
    </div>
  );
}

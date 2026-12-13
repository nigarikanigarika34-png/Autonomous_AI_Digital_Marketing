import React, { useEffect, useState } from "react";
import { Loader2, Plus, Search, ShieldAlert, Swords } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { Competitor, CompetitorComparison } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function CompetitorIntelligencePage() {
  const { businesses, selectedBusinessId } = useWorkspace();
  const activeBusiness = businesses.find((b) => b.id === selectedBusinessId);

  const [competitors, setCompetitors] = useState<Competitor[]>([]);
  const [comparisons, setComparisons] = useState<CompetitorComparison[]>([]);
  const [manualUrl, setManualUrl] = useState("");
  const [selectedCompId, setSelectedCompId] = useState<number | null>(null);
  const [loadingAction, setLoadingAction] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);

  const loadData = async (bizId: number) => {
    try {
      const [compList, compComparisons] = await Promise.all([
        api.listCompetitors(bizId),
        api.listComparisons(bizId),
      ]);
      setCompetitors(compList);
      setComparisons(compComparisons);
      if (compList.length > 0 && !selectedCompId) {
        setSelectedCompId(compList[0].id);
      }
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (selectedBusinessId) {
      void loadData(selectedBusinessId);
    } else {
      setCompetitors([]);
      setComparisons([]);
    }
  }, [selectedBusinessId]);

  if (!selectedBusinessId || !activeBusiness) {
    return (
      <EmptyState
        icon={<Swords className="h-6 w-6" />}
        title="Select or Analyze a Business First"
        description="Analyze your business website to unlock AI competitor discovery, website benchmarking, and side-by-side comparison."
        actionLabel="Analyze Website"
        actionTo="/analyze"
      />
    );
  }

  const handleDiscover = async () => {
    setError(null);
    setLoadingAction("discover");
    try {
      await api.discoverCompetitors({
        business_id: selectedBusinessId,
        manual_urls: manualUrl.trim() ? [manualUrl.trim()] : [],
        max_discover: 4,
      });
      setManualUrl("");
      await loadData(selectedBusinessId);
    } catch (err) {
      setError(err);
    } finally {
      setLoadingAction(null);
    }
  };

  const handleAddManual = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!manualUrl.trim()) return;
    setError(null);
    setLoadingAction("manual");
    try {
      await api.discoverCompetitors({
        business_id: selectedBusinessId,
        manual_urls: [manualUrl.trim()],
        max_discover: 0,
      });
      setManualUrl("");
      await loadData(selectedBusinessId);
    } catch (err) {
      setError(err);
    } finally {
      setLoadingAction(null);
    }
  };

  const handleAnalyzeCompetitor = async (competitorId: number) => {
    setError(null);
    setLoadingAction(`analyze-${competitorId}`);
    try {
      await api.analyzeCompetitor({
        business_id: selectedBusinessId,
        competitor_id: competitorId,
      });
      await loadData(selectedBusinessId);
    } catch (err) {
      setError(err);
    } finally {
      setLoadingAction(null);
    }
  };

  const handleCompare = async () => {
    if (!selectedCompId) return;
    setError(null);
    setLoadingAction("compare");
    try {
      await api.compareCompetitors({
        business_id: selectedBusinessId,
        competitor_id: selectedCompId,
      });
      await loadData(selectedBusinessId);
    } catch (err) {
      setError(err);
    } finally {
      setLoadingAction(null);
    }
  };

  const latestComparison =
    comparisons.find((c) => c.competitor_id === selectedCompId) || comparisons[0];

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Competitor Intelligence & Comparison
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Benchmark {activeBusiness.name} against competing businesses and craft an original, differentiated strategy.
          </p>
        </div>
        <button
          type="button"
          onClick={handleDiscover}
          disabled={loadingAction !== null}
          className="btn-primary"
        >
          {loadingAction === "discover" ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Search className="h-4 w-4" />
          )}
          AI Discover Competitors
        </button>
      </div>

      <ErrorAlert error={error} />

      <div className="rounded-xl border border-slate-200 bg-slate-100/70 px-4 py-3 text-xs text-slate-600 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
        <ShieldAlert className="mr-1.5 inline h-4 w-4 text-brand-500" />
        Originality Guardrail: Competitor intelligence analyzes positioning and gaps only—it never copies competitor website copy, captions, or blogs.
      </div>

      <form onSubmit={handleAddManual} className="card-surface flex flex-wrap gap-3 p-5">
        <input
          type="text"
          value={manualUrl}
          onChange={(e) => setManualUrl(e.target.value)}
          placeholder="Add a competitor website URL manually (e.g., https://competitor.com)"
          className="input-field flex-1"
        />
        <button
          type="submit"
          disabled={loadingAction !== null}
          className="btn-secondary"
        >
          <Plus className="h-4 w-4" /> Add Competitor URL
        </button>
      </form>

      {competitors.length === 0 ? (
        <EmptyState
          icon={<Swords className="h-6 w-6" />}
          title="No Competitors Added Yet"
          description="Click 'AI Discover Competitors' or add competitor URLs manually above."
        />
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {competitors.map((comp) => (
            <div key={comp.id} className="card-surface flex flex-col justify-between p-5">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="text-base font-bold text-slate-900 dark:text-white">
                      {comp.name}
                    </h3>
                    <p className="text-xs text-brand-600 dark:text-brand-400">
                      {comp.website_url}
                    </p>
                  </div>
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    {comp.discovery_source}
                  </span>
                </div>
                {comp.rationale && (
                  <p className="mt-2 text-xs text-slate-600 dark:text-slate-400">
                    {comp.rationale}
                  </p>
                )}

                {comp.latest_analysis && (
                  <div className="mt-4 space-y-2 rounded-xl bg-slate-50 p-3 text-xs dark:bg-slate-950">
                    <p className="font-semibold text-slate-800 dark:text-slate-200">
                      USPs & Positioning Signals:
                    </p>
                    <ul className="space-y-1 text-slate-600 dark:text-slate-400">
                      {comp.latest_analysis.messaging_usps.slice(0, 3).map((u, i) => (
                        <li key={i}>• {u}</li>
                      ))}
                    </ul>
                    <p className="pt-1 font-semibold text-slate-800 dark:text-slate-200">
                      Identified Content/SEO Gaps:
                    </p>
                    <ul className="space-y-1 text-slate-600 dark:text-slate-400">
                      {comp.latest_analysis.content_seo_gaps.slice(0, 3).map((g, i) => (
                        <li key={i}>• {g}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              <div className="mt-4 flex gap-2">
                <button
                  type="button"
                  onClick={() => handleAnalyzeCompetitor(comp.id)}
                  disabled={loadingAction !== null}
                  className="btn-secondary text-xs"
                >
                  {loadingAction === `analyze-${comp.id}` ? (
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                  ) : null}
                  {comp.latest_analysis ? "Re-Analyze Website" : "Crawl & Analyze Website"}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Module 10: Two-Business Deep Comparison */}
      {competitors.length > 0 && (
        <div className="card-surface space-y-5 p-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-bold text-slate-900 dark:text-white">
                Head-to-Head Industry Comparison (Module 10)
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Compare {activeBusiness.name} against a competing business to uncover untapped opportunities and a differentiated strategy.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <select
                value={selectedCompId ?? ""}
                onChange={(e) => setSelectedCompId(Number(e.target.value))}
                className="input-field w-auto"
              >
                {competitors.map((c) => (
                  <option key={c.id} value={c.id}>
                    vs. {c.name}
                  </option>
                ))}
              </select>
              <button
                type="button"
                onClick={handleCompare}
                disabled={loadingAction !== null}
                className="btn-primary"
              >
                {loadingAction === "compare" ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Swords className="h-4 w-4" />
                )}
                Compare & Differentiate
              </button>
            </div>
          </div>

          {latestComparison && (
            <div className="grid gap-4 lg:grid-cols-2">
              <div className="rounded-xl bg-slate-50 p-4 text-xs dark:bg-slate-950">
                <p className="font-bold text-slate-900 dark:text-white">
                  Positioning & Product Differences
                </p>
                <pre className="mt-2 whitespace-pre-wrap font-sans text-slate-600 dark:text-slate-400">
                  {JSON.stringify(
                    {
                      positioning: latestComparison.positioning_differences,
                      products: latestComparison.product_service_differences,
                    },
                    null,
                    2
                  )}
                </pre>
              </div>
              <div className="rounded-xl bg-slate-50 p-4 text-xs dark:bg-slate-950">
                <p className="font-bold text-slate-900 dark:text-white">
                  Content Strategy, Audience Overlap & Persona Differences
                </p>
                <pre className="mt-2 whitespace-pre-wrap font-sans text-slate-600 dark:text-slate-400">
                  {JSON.stringify(
                    {
                      content_strategy: latestComparison.content_strategy_differences,
                      audience_overlap: latestComparison.audience_overlap,
                      persona_differences: latestComparison.persona_differences,
                    },
                    null,
                    2
                  )}
                </pre>
              </div>
              <div className="rounded-xl bg-slate-50 p-4 text-xs dark:bg-slate-950">
                <p className="font-bold text-slate-900 dark:text-white">
                  SEO Keyword Gaps & Untapped Opportunities
                </p>
                <ul className="mt-2 space-y-1 text-slate-600 dark:text-slate-400">
                  {latestComparison.seo_keyword_gaps.map((g, i) => (
                    <li key={i}>• Keyword Gap: {g}</li>
                  ))}
                  {latestComparison.untapped_opportunities.map((o, i) => (
                    <li key={`o-${i}`} className="text-emerald-600 dark:text-emerald-400">
                      ★ Opportunity: {o}
                    </li>
                  ))}
                </ul>
              </div>
              <div className="rounded-xl border border-brand-200 bg-brand-50/60 p-4 text-xs dark:border-brand-900 dark:bg-brand-950/30">
                <p className="font-bold text-brand-700 dark:text-brand-300">
                  Differentiated Marketing Strategy
                </p>
                <pre className="mt-2 whitespace-pre-wrap font-sans text-slate-700 dark:text-slate-300">
                  {JSON.stringify(latestComparison.differentiated_strategy, null, 2)}
                </pre>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

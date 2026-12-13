import { useEffect, useState } from "react";
import { Info, Loader2, Search, Sparkles } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { SEORecommendation } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function SEOIntelligencePage() {
  const { selectedBusinessId } = useWorkspace();
  const [reports, setReports] = useState<SEORecommendation[]>([]);
  const [focusTopics, setFocusTopics] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const load = async (bizId: number) => {
    try {
      const res = await api.listSEO(bizId);
      setReports(res);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (selectedBusinessId) void load(selectedBusinessId);
    else setReports([]);
  }, [selectedBusinessId]);

  if (!selectedBusinessId) {
    return (
      <EmptyState
        icon={<Search className="h-6 w-6" />}
        title="No Business Selected"
        description="Analyze a business website first to generate SEO keyword clusters, meta tags, and competitor gaps."
        actionLabel="Analyze Website"
        actionTo="/analyze"
      />
    );
  }

  const handleAnalyze = async () => {
    setError(null);
    setLoading(true);
    try {
      const topics = focusTopics
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean);
      const created = await api.analyzeSEO({
        business_id: selectedBusinessId,
        focus_topics: topics,
      });
      setReports((prev) => [created, ...prev]);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  const latest = reports[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            SEO Intelligence Engine
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Search intent keyword architecture, on-page fixes, meta suggestions, and competitor keyword gaps.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <input
            type="text"
            value={focusTopics}
            onChange={(e) => setFocusTopics(e.target.value)}
            placeholder="Optional focus topics (comma-separated)"
            className="input-field w-64"
          />
          <button type="button" onClick={handleAnalyze} disabled={loading} className="btn-primary">
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Run SEO Analysis
          </button>
        </div>
      </div>

      <ErrorAlert error={error} />

      {!latest ? (
        <EmptyState
          icon={<Search className="h-6 w-6" />}
          title="No SEO Recommendations Yet"
          description="Run the SEO Research Agent to generate primary, secondary, and long-tail keyword recommendations."
          actionLabel="Run SEO Analysis"
          onAction={handleAnalyze}
        />
      ) : (
        <div className="space-y-6">
          <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/40 dark:text-amber-200">
            <Info className="mr-1.5 inline h-4 w-4" />
            {latest.metrics_disclaimer}
          </div>

          {[
            { title: "Primary Keywords", items: latest.primary_keywords },
            { title: "Secondary Keywords", items: latest.secondary_keywords },
            { title: "Long-Tail Keywords", items: latest.long_tail_keywords },
          ].map((group) => (
            <div key={group.title} className="card-surface p-6">
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                {group.title}
              </h2>
              <div className="mt-3 overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500 dark:border-slate-800">
                      <th className="py-2 pr-4">Keyword</th>
                      <th className="py-2 pr-4">Search Intent</th>
                      <th className="py-2 pr-4">Difficulty</th>
                      <th className="py-2">Search Volume</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                    {group.items.map((kw, idx) => (
                      <tr key={idx}>
                        <td className="py-2.5 pr-4 font-semibold text-slate-900 dark:text-white">
                          {kw.keyword}
                        </td>
                        <td className="py-2.5 pr-4">{kw.search_intent}</td>
                        <td className="py-2.5 pr-4 text-amber-700 dark:text-amber-300">
                          {kw.difficulty_label}
                        </td>
                        <td className="py-2.5 text-slate-500">{kw.search_volume_label}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ))}

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="card-surface p-6">
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                Blog Titles & Content Topics
              </h2>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.blog_titles.map((bt, i) => (
                  <li key={i}>• {bt}</li>
                ))}
              </ul>
            </div>
            <div className="card-surface p-6">
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                On-Page SEO & Competitor Keyword Gaps
              </h2>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.on_page_recommendations.map((rec, i) => (
                  <li key={i}>✓ {rec}</li>
                ))}
                {latest.competitor_keyword_gaps.map((gap, i) => (
                  <li key={`g-${i}`} className="text-brand-600 dark:text-brand-400">
                    → Gap: {gap}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="card-surface p-6">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">
              Meta Title & Description Suggestions
            </h2>
            <div className="mt-3 grid gap-4 md:grid-cols-2">
              {latest.meta_suggestions.map((m, idx) => (
                <div
                  key={idx}
                  className="rounded-xl border border-slate-200 p-4 text-xs dark:border-slate-800"
                >
                  <p className="font-bold uppercase text-brand-600 dark:text-brand-400">
                    {m.page_type}
                  </p>
                  <p className="mt-1 font-semibold text-slate-900 dark:text-white">
                    {m.meta_title}
                  </p>
                  <p className="mt-1 text-slate-600 dark:text-slate-400">
                    {m.meta_description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

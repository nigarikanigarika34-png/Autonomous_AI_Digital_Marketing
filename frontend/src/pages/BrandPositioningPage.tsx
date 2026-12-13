import { useEffect, useState } from "react";
import { Compass, Loader2, Sparkles } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { BrandPositioning } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function BrandPositioningPage() {
  const { selectedBusinessId, refreshStrategies } = useWorkspace();
  const [items, setItems] = useState<BrandPositioning[]>([]);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const load = async (bizId: number) => {
    try {
      const res = await api.listBrandPositionings(bizId);
      setItems(res);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (selectedBusinessId) void load(selectedBusinessId);
    else setItems([]);
  }, [selectedBusinessId]);

  if (!selectedBusinessId) {
    return (
      <EmptyState
        icon={<Compass className="h-6 w-6" />}
        title="No Business Selected"
        description="Analyze a business website first to evaluate brand identity, USPs, strengths, weaknesses, and growth opportunities."
        actionLabel="Analyze Website"
        actionTo="/analyze"
      />
    );
  }

  const handleGenerate = async () => {
    setError(null);
    setGenerating(true);
    try {
      const res = await api.generateStrategy({
        business_id: selectedBusinessId,
        include_brand_positioning: true,
        include_personas: true,
        include_platform_strategies: true,
        run_async: false,
      });
      if (res.mode === "sync") {
        await refreshStrategies(selectedBusinessId, res.strategy.id);
      }
      await load(selectedBusinessId);
    } catch (err) {
      setError(err);
    } finally {
      setGenerating(false);
    }
  };

  const latest = items[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            AI Brand Positioning Analysis
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Brand identity, unique selling propositions, SWOT analysis, and market differentiation.
          </p>
        </div>
        <button type="button" onClick={handleGenerate} disabled={generating} className="btn-primary">
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {latest ? "Regenerate Positioning & Strategy" : "Generate Brand & Strategy"}
        </button>
      </div>

      <ErrorAlert error={error} />

      {!latest ? (
        <EmptyState
          icon={<Compass className="h-6 w-6" />}
          title="Brand Positioning Not Generated Yet"
          description="Run the Brand Positioning and Strategy Agents to uncover strengths, gaps, and actionable positioning recommendations."
          actionLabel="Generate Positioning"
          onAction={handleGenerate}
        />
      ) : (
        <div className="space-y-6">
          <div className="card-surface border-brand-200 p-6 dark:border-brand-900">
            <p className="text-xs font-semibold uppercase tracking-wide text-brand-600 dark:text-brand-400">
              Recommended Positioning Statement
            </p>
            <p className="mt-2 text-lg font-medium text-slate-900 dark:text-white">
              {latest.positioning_statement}
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="card-surface p-6">
              <h2 className="text-base font-semibold text-emerald-600 dark:text-emerald-400">
                Brand Strengths
              </h2>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.strengths.map((s, i) => (
                  <li key={i}>• {s}</li>
                ))}
              </ul>
            </div>
            <div className="card-surface p-6">
              <h2 className="text-base font-semibold text-rose-600 dark:text-rose-400">
                Brand Weaknesses
              </h2>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.weaknesses.map((w, i) => (
                  <li key={i}>• {w}</li>
                ))}
              </ul>
            </div>
            <div className="card-surface p-6">
              <h2 className="text-base font-semibold text-slate-900 dark:text-white">
                Unique Selling Propositions & Differentiation
              </h2>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.unique_selling_propositions.map((u, i) => (
                  <li key={i}>★ {u}</li>
                ))}
                {latest.market_differentiation.map((d, i) => (
                  <li key={`d-${i}`} className="text-slate-500 dark:text-slate-400">
                    • {d}
                  </li>
                ))}
              </ul>
            </div>
            <div className="card-surface p-6">
              <h2 className="text-base font-semibold text-slate-900 dark:text-white">
                Marketing Gaps & Growth Opportunities
              </h2>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.marketing_gaps.map((g, i) => (
                  <li key={i}>• Gap: {g}</li>
                ))}
                {latest.growth_opportunities.map((o, i) => (
                  <li key={`o-${i}`} className="text-emerald-700 dark:text-emerald-400">
                    → Opportunity: {o}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="card-surface p-6">
            <h2 className="text-base font-semibold text-slate-900 dark:text-white">
              Actionable Positioning Recommendations
            </h2>
            <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm text-slate-700 dark:text-slate-300">
              {latest.recommendations.map((r, i) => (
                <li key={i}>{r}</li>
              ))}
            </ol>
          </div>
        </div>
      )}
    </div>
  );
}

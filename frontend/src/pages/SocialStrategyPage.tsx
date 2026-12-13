import { useState } from "react";
import { Loader2, Share2, Sparkles } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function SocialStrategyPage() {
  const {
    selectedBusinessId,
    strategies,
    selectedStrategyId,
    refreshStrategies,
  } = useWorkspace();
  const [activeIdx, setActiveIdx] = useState(0);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<unknown>(null);

  if (!selectedBusinessId) {
    return (
      <EmptyState
        icon={<Share2 className="h-6 w-6" />}
        title="No Business Selected"
        description="Analyze a business website first to build channel strategies for Instagram, Facebook, LinkedIn, and Google."
        actionLabel="Analyze Website"
        actionTo="/analyze"
      />
    );
  }

  const activeStrategy = strategies.find((s) => s.id === selectedStrategyId) || strategies[0];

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
    } catch (err) {
      setError(err);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Platform-Specific Marketing Strategies
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Dedicated strategies for Instagram, Facebook, LinkedIn, and Google Search & Ads—with organic and paid tracks kept separate.
          </p>
        </div>
        <button type="button" onClick={handleGenerate} disabled={generating} className="btn-primary">
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {activeStrategy ? "Generate New Strategy" : "Generate Full Strategy"}
        </button>
      </div>

      <ErrorAlert error={error} />

      {!activeStrategy || activeStrategy.platform_strategies.length === 0 ? (
        <EmptyState
          icon={<Share2 className="h-6 w-6" />}
          title="No Platform Strategies Generated Yet"
          description="Run the Social Media Strategy Agent to create tailored organic and paid playbooks across all 4 core channels."
          actionLabel="Generate Strategies"
          onAction={handleGenerate}
        />
      ) : (
        <div className="space-y-6">
          <div className="card-surface p-6">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              {activeStrategy.title}
            </h2>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
              {activeStrategy.executive_summary}
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            {activeStrategy.platform_strategies.map((ps, idx) => (
              <button
                key={ps.id}
                type="button"
                onClick={() => setActiveIdx(idx)}
                className={`rounded-xl px-4 py-2 text-sm font-semibold transition ${
                  activeIdx === idx
                    ? "bg-brand-600 text-white"
                    : "border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300"
                }`}
              >
                {ps.platform}
              </button>
            ))}
          </div>

          {(() => {
            const ps = activeStrategy.platform_strategies[activeIdx] || activeStrategy.platform_strategies[0];
            if (!ps) return null;
            return (
              <div className="space-y-6">
                <div className="grid gap-6 lg:grid-cols-2">
                  <div className="card-surface border-emerald-200 p-6 dark:border-emerald-900/60">
                    <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-semibold text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                      Organic Marketing Track
                    </span>
                    <h3 className="mt-3 text-base font-bold text-slate-900 dark:text-white">
                      {ps.platform} — Organic Growth Plan
                    </h3>
                    <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
                      {ps.content_strategy}
                    </p>
                    <p className="mt-3 text-xs font-semibold text-slate-500">
                      Posting Frequency: {ps.posting_frequency}
                    </p>
                    <pre className="mt-3 whitespace-pre-wrap rounded-xl bg-slate-50 p-3 font-sans text-xs text-slate-700 dark:bg-slate-950 dark:text-slate-300">
                      {JSON.stringify(ps.organic_strategy, null, 2)}
                    </pre>
                  </div>

                  <div className="card-surface border-sky-200 p-6 dark:border-sky-900/60">
                    <span className="rounded-full bg-sky-100 px-2.5 py-0.5 text-xs font-semibold text-sky-800 dark:bg-sky-950 dark:text-sky-300">
                      Paid Advertising Track
                    </span>
                    <h3 className="mt-3 text-base font-bold text-slate-900 dark:text-white">
                      {ps.platform} — Paid Campaign Plan
                    </h3>
                    <p className="mt-2 text-xs text-slate-500">
                      Target Audience: {ps.target_audience}
                    </p>
                    <pre className="mt-3 whitespace-pre-wrap rounded-xl bg-slate-50 p-3 font-sans text-xs text-slate-700 dark:bg-slate-950 dark:text-slate-300">
                      {JSON.stringify(ps.paid_strategy, null, 2)}
                    </pre>
                  </div>
                </div>

                <div className="grid gap-6 md:grid-cols-3">
                  <div className="card-surface p-5 text-xs">
                    <h4 className="font-bold text-slate-900 dark:text-white">
                      Objectives & Formats
                    </h4>
                    <ul className="mt-2 space-y-1 text-slate-600 dark:text-slate-400">
                      {ps.marketing_objectives.map((o, i) => (
                        <li key={i}>• {o}</li>
                      ))}
                    </ul>
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {ps.recommended_formats.map((f, i) => (
                        <span
                          key={i}
                          className="rounded bg-slate-100 px-2 py-0.5 font-medium dark:bg-slate-800"
                        >
                          {f}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="card-surface p-5 text-xs">
                    <h4 className="font-bold text-slate-900 dark:text-white">
                      Engagement & Campaign Ideas
                    </h4>
                    <ul className="mt-2 space-y-1 text-slate-600 dark:text-slate-400">
                      {ps.engagement_strategy.map((e, i) => (
                        <li key={i}>• {e}</li>
                      ))}
                      {ps.campaign_recommendations.map((c, i) => (
                        <li key={`c-${i}`} className="text-brand-600 dark:text-brand-400">
                          → {c}
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div className="card-surface p-5 text-xs">
                    <h4 className="font-bold text-slate-900 dark:text-white">
                      KPIs & Expected Outcome Assumptions
                    </h4>
                    <ul className="mt-2 space-y-1 text-slate-600 dark:text-slate-400">
                      {ps.kpis.map((k, i) => (
                        <li key={i}>• KPI: {k}</li>
                      ))}
                      {ps.expected_outcomes_assumptions.map((a, i) => (
                        <li key={`a-${i}`} className="text-amber-700 dark:text-amber-300">
                          ~ {a}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            );
          })()}
        </div>
      )}
    </div>
  );
}

import { useEffect, useState } from "react";
import { Award, Info, Loader2, Sparkles } from "lucide-react";
import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { StrategyEvaluation } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function StrategyEvaluationPage() {
  const { selectedStrategyId } = useWorkspace();
  const [evaluations, setEvaluations] = useState<StrategyEvaluation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const load = async (strategyId: number) => {
    try {
      const res = await api.listEvaluations(strategyId);
      setEvaluations(res);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (selectedStrategyId) void load(selectedStrategyId);
    else setEvaluations([]);
  }, [selectedStrategyId]);

  if (!selectedStrategyId) {
    return (
      <EmptyState
        icon={<Award className="h-6 w-6" />}
        title="Generate a Marketing Strategy First"
        description="Select or generate a marketing strategy to run an 8-dimension AI quality evaluation."
        actionLabel="Go to Social Strategy"
        actionTo="/social-strategy"
      />
    );
  }

  const handleEvaluate = async () => {
    setError(null);
    setLoading(true);
    try {
      const ev = await api.evaluateStrategy({ strategy_id: selectedStrategyId });
      setEvaluations((prev) => [ev, ...prev]);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  const latest = evaluations[0];
  const radarData = latest
    ? Object.entries(latest.category_scores).map(([k, v]) => ({
        dimension: k.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase()),
        score: v,
      }))
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            AI Strategy Evaluation Engine
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Independent audit across audience relevance, brand alignment, differentiation, content, SEO, feasibility, budget, and platform fit.
          </p>
        </div>
        <button type="button" onClick={handleEvaluate} disabled={loading} className="btn-primary">
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {latest ? "Re-Evaluate Strategy" : "Evaluate Strategy"}
        </button>
      </div>

      <ErrorAlert error={error} />

      {!latest ? (
        <EmptyState
          icon={<Award className="h-6 w-6" />}
          title="Strategy Not Evaluated Yet"
          description="Run the Strategy Evaluation Agent to receive an 8-category scorecard, missing elements audit, and improvement suggestions."
          actionLabel="Evaluate Strategy"
          onAction={handleEvaluate}
        />
      ) : (
        <div className="space-y-6">
          <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/40 dark:text-amber-200">
            <Info className="mr-1.5 inline h-4 w-4" />
            {latest.advisory_disclaimer}
          </div>

          <div className="grid gap-6 lg:grid-cols-3">
            <div className="card-surface flex flex-col items-center justify-center p-6 text-center">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Overall Advisory Score
              </p>
              <p className="mt-3 text-5xl font-extrabold text-brand-600 dark:text-brand-400">
                {latest.overall_score}
                <span className="text-xl text-slate-400"> / 100</span>
              </p>
              <div className="mt-6 w-full space-y-2 text-left text-xs">
                {Object.entries(latest.category_scores).map(([k, v]) => (
                  <div key={k} className="flex items-center justify-between">
                    <span className="capitalize text-slate-600 dark:text-slate-400">
                      {k.replace(/_/g, " ")}
                    </span>
                    <span className="font-bold text-slate-900 dark:text-white">{v}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card-surface p-6 lg:col-span-2">
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                8-Dimension Strategy Radar
              </h2>
              <div className="mt-2 h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={radarData}>
                    <PolarGrid />
                    <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 11 }} />
                    <PolarRadiusAxis angle={30} domain={[0, 100]} />
                    <Radar
                      name="Score"
                      dataKey="score"
                      stroke="#4f46e5"
                      fill="#4f46e5"
                      fillOpacity={0.35}
                    />
                    <Tooltip />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="card-surface p-6">
              <h3 className="text-base font-bold text-emerald-600 dark:text-emerald-400">
                Strengths
              </h3>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.strengths.map((s, i) => (
                  <li key={i}>• {s}</li>
                ))}
              </ul>
            </div>
            <div className="card-surface p-6">
              <h3 className="text-base font-bold text-rose-600 dark:text-rose-400">
                Weaknesses
              </h3>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.weaknesses.map((w, i) => (
                  <li key={i}>• {w}</li>
                ))}
              </ul>
            </div>
            <div className="card-surface p-6">
              <h3 className="text-base font-bold text-amber-600 dark:text-amber-400">
                Missing Elements
              </h3>
              {latest.missing_elements.length === 0 ? (
                <p className="mt-2 text-sm text-slate-500">All major strategy modules are populated.</p>
              ) : (
                <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                  {latest.missing_elements.map((m, i) => (
                    <li key={i}>• {m}</li>
                  ))}
                </ul>
              )}
            </div>
            <div className="card-surface p-6">
              <h3 className="text-base font-bold text-brand-600 dark:text-brand-400">
                Improvement Suggestions
              </h3>
              <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                {latest.improvement_suggestions.map((imp, i) => (
                  <li key={i}>→ {imp}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

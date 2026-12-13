import { useEffect, useState } from "react";
import { Info, Loader2, Sparkles, Users } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { CustomerPersona } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function CustomerPersonasPage() {
  const { selectedBusinessId, refreshStrategies } = useWorkspace();
  const [personas, setPersonas] = useState<CustomerPersona[]>([]);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const load = async (bizId: number) => {
    try {
      const res = await api.listPersonas(bizId);
      setPersonas(res);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (selectedBusinessId) void load(selectedBusinessId);
    else setPersonas([]);
  }, [selectedBusinessId]);

  if (!selectedBusinessId) {
    return (
      <EmptyState
        icon={<Users className="h-6 w-6" />}
        title="No Business Selected"
        description="Analyze a business website first to generate target customer personas."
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
        persona_count: 3,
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

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Customer Personas
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Audience segments, pain points, motivations, and channel preferences.
          </p>
        </div>
        <button type="button" onClick={handleGenerate} disabled={generating} className="btn-primary">
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          Generate Personas
        </button>
      </div>

      <ErrorAlert error={error} />

      <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/40 dark:text-amber-200">
        <Info className="mr-1.5 inline h-4 w-4" />
        Transparency Notice: All persona demographics and behavioral attributes below are labeled as
        AI-estimated profiles inferred from public business data—not verified first-party customer survey records.
      </div>

      {personas.length === 0 ? (
        <EmptyState
          icon={<Users className="h-6 w-6" />}
          title="No Customer Personas Generated Yet"
          description="Generate detailed buyer personas to guide channel targeting and content messaging."
          actionLabel="Generate Personas"
          onAction={handleGenerate}
        />
      ) : (
        <div className="grid gap-6 lg:grid-cols-3">
          {personas.map((p) => (
            <div key={p.id} className="card-surface flex flex-col justify-between p-6">
              <div className="space-y-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                      {p.name}
                    </h3>
                    <p className="text-xs font-medium text-brand-600 dark:text-brand-400">
                      {p.occupation} • {p.age_range}
                    </p>
                    <p className="text-xs text-slate-500">{p.location}</p>
                  </div>
                  {p.is_estimated && (
                    <span className="shrink-0 rounded-full bg-amber-100 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800 dark:bg-amber-950 dark:text-amber-300">
                      Estimated
                    </span>
                  )}
                </div>

                <div className="space-y-2.5 text-xs">
                  <div>
                    <p className="font-semibold text-slate-800 dark:text-slate-200">Pain Points</p>
                    <ul className="mt-1 space-y-1 text-slate-600 dark:text-slate-400">
                      {p.pain_points.map((x, i) => (
                        <li key={i}>• {x}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="font-semibold text-slate-800 dark:text-slate-200">Buying Motivations</p>
                    <ul className="mt-1 space-y-1 text-slate-600 dark:text-slate-400">
                      {p.buying_motivations.map((x, i) => (
                        <li key={i}>• {x}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="font-semibold text-slate-800 dark:text-slate-200">Online Behavior & Decision Factors</p>
                    <ul className="mt-1 space-y-1 text-slate-600 dark:text-slate-400">
                      {p.online_behavior.slice(0, 3).map((x, i) => (
                        <li key={i}>• {x}</li>
                      ))}
                      {p.purchase_decision_factors.slice(0, 2).map((x, i) => (
                        <li key={`df-${i}`}>✓ {x}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="font-semibold text-slate-800 dark:text-slate-200">Preferred Social Platforms</p>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {p.preferred_social_platforms.map((pl, i) => (
                        <span
                          key={i}
                          className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                        >
                          {pl}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              {p.estimation_basis && (
                <p className="mt-4 border-t border-slate-200 pt-3 text-[11px] text-slate-500 dark:border-slate-800">
                  {p.estimation_basis}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

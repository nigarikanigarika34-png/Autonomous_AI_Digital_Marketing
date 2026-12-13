import React, { useEffect, useState } from "react";
import { Info, Loader2, Megaphone, Sparkles } from "lucide-react";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { MarketingCampaign } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

const COLORS = ["#4f46e5", "#0ea5e9", "#10b981", "#f59e0b", "#ec4899"];

export function CampaignPlannerPage() {
  const { selectedStrategyId } = useWorkspace();
  const [campaigns, setCampaigns] = useState<MarketingCampaign[]>([]);
  const [totalBudget, setTotalBudget] = useState("5000");
  const [currency, setCurrency] = useState("USD");
  const [duration, setDuration] = useState("30 days");
  const [primaryGoal, setPrimaryGoal] = useState("");
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const load = async (strategyId: number) => {
    try {
      const res = await api.listCampaigns(strategyId);
      setCampaigns(res);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (selectedStrategyId) void load(selectedStrategyId);
    else setCampaigns([]);
  }, [selectedStrategyId]);

  if (!selectedStrategyId) {
    return (
      <EmptyState
        icon={<Megaphone className="h-6 w-6" />}
        title="Generate a Marketing Strategy First"
        description="Campaign plans and channel budget allocations build upon an active marketing strategy."
        actionLabel="Go to Social Strategy"
        actionTo="/social-strategy"
      />
    );
  }

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setGenerating(true);
    try {
      const res = await api.generateCampaigns({
        strategy_id: selectedStrategyId,
        total_budget: Number(totalBudget),
        currency,
        duration,
        primary_goal: primaryGoal.trim() || undefined,
      });
      setCampaigns(res);
    } catch (err) {
      setError(err);
    } finally {
      setGenerating(false);
    }
  };

  const chartData = campaigns.map((c) => ({
    name: c.platform,
    value: c.recommended_budget,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Marketing Campaign & Budget Planner
        </h1>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          Enter your total marketing budget and currency to generate channel allocations, creative briefs, and KPI measurement plans.
        </p>
      </div>

      <ErrorAlert error={error} />

      <form onSubmit={handleGenerate} className="card-surface grid gap-4 p-6 md:grid-cols-5">
        <div>
          <label className="mb-1 block text-xs font-semibold text-slate-500">Total Budget</label>
          <input
            type="number"
            min="1"
            step="any"
            required
            value={totalBudget}
            onChange={(e) => setTotalBudget(e.target.value)}
            className="input-field"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-semibold text-slate-500">Currency</label>
          <select
            value={currency}
            onChange={(e) => setCurrency(e.target.value)}
            className="input-field"
          >
            <option value="USD">USD</option>
            <option value="EUR">EUR</option>
            <option value="GBP">GBP</option>
            <option value="INR">INR</option>
            <option value="CAD">CAD</option>
            <option value="AUD">AUD</option>
          </select>
        </div>
        <div>
          <label className="mb-1 block text-xs font-semibold text-slate-500">Duration</label>
          <input
            type="text"
            value={duration}
            onChange={(e) => setDuration(e.target.value)}
            className="input-field"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-semibold text-slate-500">
            Primary Goal (Optional)
          </label>
          <input
            type="text"
            value={primaryGoal}
            onChange={(e) => setPrimaryGoal(e.target.value)}
            placeholder="Lead generation / Sales"
            className="input-field"
          />
        </div>
        <div className="flex items-end">
          <button type="submit" disabled={generating} className="btn-primary w-full">
            {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Plan Campaigns
          </button>
        </div>
      </form>

      {campaigns.length === 0 ? (
        <EmptyState
          icon={<Megaphone className="h-6 w-6" />}
          title="No Campaigns Planned Yet"
          description="Submit your budget above to compute deterministic channel allocations and campaign creatives."
        />
      ) : (
        <>
          <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900 dark:border-amber-900/60 dark:bg-amber-950/40 dark:text-amber-200">
            <Info className="mr-1.5 inline h-4 w-4" />
            {campaigns[0].budget_disclaimer}
          </div>

          <div className="grid gap-6 lg:grid-cols-3">
            <div className="card-surface p-6">
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                Budget Allocation by Platform
              </h2>
              <div className="mt-4 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={chartData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      label
                    >
                      {chartData.map((_, idx) => (
                        <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="space-y-4 lg:col-span-2">
              {campaigns.map((c) => (
                <div key={c.id} className="card-surface p-5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <h3 className="text-base font-bold text-slate-900 dark:text-white">
                        {c.campaign_name}
                      </h3>
                      <p className="text-xs text-slate-500">
                        {c.platform} • {c.campaign_objective} • {c.duration}
                      </p>
                    </div>
                    <span className="rounded-xl bg-brand-50 px-3 py-1 text-sm font-bold text-brand-700 dark:bg-brand-950 dark:text-brand-300">
                      {c.currency} {c.recommended_budget.toLocaleString()} (
                      {String(c.budget_allocation?.share_percent ?? "")}%)
                    </span>
                  </div>

                  <p className="mt-2 text-xs text-slate-600 dark:text-slate-400">
                    <b>Target Audience:</b> {c.target_audience}
                  </p>

                  <div className="mt-3 grid gap-3 text-xs md:grid-cols-2">
                    <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-950">
                      <p className="font-semibold text-slate-800 dark:text-slate-200">
                        Creatives & Messaging
                      </p>
                      <ul className="mt-1 space-y-1 text-slate-600 dark:text-slate-400">
                        {c.creative_recommendations.map((cr, i) => (
                          <li key={i}>• {cr}</li>
                        ))}
                      </ul>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-950">
                      <p className="font-semibold text-slate-800 dark:text-slate-200">
                        KPIs & Measurement Plan
                      </p>
                      <ul className="mt-1 space-y-1 text-slate-600 dark:text-slate-400">
                        {c.kpis.map((k, i) => (
                          <li key={i}>• KPI: {k}</li>
                        ))}
                        {c.measurement_plan.map((m, i) => (
                          <li key={`m-${i}`}>✓ {m}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}

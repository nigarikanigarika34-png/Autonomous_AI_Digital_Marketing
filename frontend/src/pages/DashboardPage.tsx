import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Award,
  Building2,
  CalendarCheck,
  Compass,
  PlusCircle,
  Search,
  Swords,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../services/api";
import type { DashboardSummary } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    let active = true;
    api
      .getDashboardSummary()
      .then((data) => {
        if (active) setSummary(data);
      })
      .catch((err) => {
        if (active) setError(err);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-64 animate-pulse rounded-lg bg-slate-200 dark:bg-slate-800" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="card-surface h-28 animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error) return <ErrorAlert error={error} />;

  const kpis = [
    {
      label: "Total Analyzed Businesses",
      value: summary?.total_analyzed_businesses ?? 0,
      icon: Building2,
      color: "text-brand-600 dark:text-brand-400",
    },
    {
      label: "Competitors Identified",
      value: summary?.competitors_identified ?? 0,
      icon: Swords,
      color: "text-amber-600 dark:text-amber-400",
    },
    {
      label: "Generated Strategies",
      value: summary?.generated_strategies ?? 0,
      icon: Compass,
      color: "text-emerald-600 dark:text-emerald-400",
    },
    {
      label: "Content Calendar Progress",
      value: `${summary?.content_calendar_progress_pct ?? 0}% (${summary?.content_calendar_items_count ?? 0} posts)`,
      icon: CalendarCheck,
      color: "text-sky-600 dark:text-sky-400",
    },
    {
      label: "SEO Opportunities",
      value: summary?.seo_opportunities_count ?? 0,
      icon: Search,
      color: "text-purple-600 dark:text-purple-400",
    },
    {
      label: "Strategy Evaluation Score",
      value:
        summary?.average_evaluation_score !== null &&
        summary?.average_evaluation_score !== undefined
          ? `${summary.average_evaluation_score} / 100`
          : "Not evaluated",
      icon: Award,
      color: "text-rose-600 dark:text-rose-400",
    },
  ];

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Executive Marketing Intelligence Dashboard
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Live portfolio overview across analyzed businesses, competitors, strategies, and evaluations.
          </p>
        </div>
        <Link to="/analyze" className="btn-primary">
          <PlusCircle className="h-4 w-4" /> New Business Analysis
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {kpis.map((k) => {
          const Icon = k.icon;
          return (
            <div key={k.label} className="card-surface p-5">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                  {k.label}
                </p>
                <Icon className={`h-5 w-5 ${k.color}`} />
              </div>
              <p className="mt-3 text-2xl font-bold text-slate-900 dark:text-white">
                {k.value}
              </p>
            </div>
          );
        })}
      </div>

      {(summary?.total_analyzed_businesses ?? 0) === 0 ? (
        <EmptyState
          icon={<Building2 className="h-6 w-6" />}
          title="No Business Analyses Yet"
          description="Enter your business website URL to crawl public pages, discover competitors, generate personas, and build a 30-day marketing plan."
          actionLabel="Analyze Your First Website"
          actionTo="/analyze"
        />
      ) : (
        <>
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="card-surface p-6">
              <h2 className="text-base font-semibold text-slate-900 dark:text-white">
                Businesses by Industry
              </h2>
              <div className="mt-4 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={summary?.businesses_by_industry ?? []}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                    <XAxis dataKey="industry" tick={{ fontSize: 12 }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card-surface p-6">
              <h2 className="text-base font-semibold text-slate-900 dark:text-white">
                Advisory Strategy Evaluation Trend
              </h2>
              {summary?.evaluation_score_history.length ? (
                <div className="mt-4 h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={summary.evaluation_score_history}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                      <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                      <Tooltip />
                      <Line
                        type="monotone"
                        dataKey="score"
                        stroke="#10b981"
                        strokeWidth={2.5}
                        dot={{ r: 4 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="flex h-64 items-center justify-center text-sm text-slate-500 dark:text-slate-400">
                  Run Strategy Evaluation on a generated strategy to view advisory score history.
                </div>
              )}
            </div>
          </div>

          <div className="card-surface p-6">
            <h2 className="text-base font-semibold text-slate-900 dark:text-white">
              Recent Analysis History
            </h2>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800">
                    <th className="py-2.5 pr-4">Business</th>
                    <th className="py-2.5 pr-4">Website</th>
                    <th className="py-2.5 pr-4">Industry</th>
                    <th className="py-2.5 text-right">Updated</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                  {summary?.recent_analyses.map((item) => (
                    <tr key={item.id}>
                      <td className="py-3 pr-4 font-medium text-slate-900 dark:text-white">
                        <Link to="/website-analysis" className="hover:text-brand-500">
                          {item.name}
                        </Link>
                      </td>
                      <td className="py-3 pr-4 text-slate-600 dark:text-slate-400">
                        {item.website_url}
                      </td>
                      <td className="py-3 pr-4 text-slate-600 dark:text-slate-400">
                        {item.industry}
                      </td>
                      <td className="py-3 text-right text-xs text-slate-500">
                        {new Date(item.updated_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

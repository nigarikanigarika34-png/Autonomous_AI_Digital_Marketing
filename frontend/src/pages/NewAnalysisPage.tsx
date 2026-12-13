import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Bot, CheckCircle2, Globe, Loader2, Shield } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { AnalysisJob } from "../types";
import { ErrorAlert } from "../components/ErrorAlert";

export function NewAnalysisPage() {
  const navigate = useNavigate();
  const { refreshBusinesses } = useWorkspace();

  const [websiteUrl, setWebsiteUrl] = useState("");
  const [businessName, setBusinessName] = useState("");
  const [industryHint, setIndustryHint] = useState("");
  const [locationHint, setLocationHint] = useState("");
  const [usePlaywright, setUsePlaywright] = useState(false);
  const [runAsync, setRunAsync] = useState(true);

  const [submitting, setSubmitting] = useState(false);
  const [job, setJob] = useState<AnalysisJob | null>(null);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    if (!job || job.status === "completed" || job.status === "failed") return;
    const timer = window.setInterval(async () => {
      try {
        const updated = await api.getJobStatus(job.id);
        setJob(updated);
        if (updated.status === "completed") {
          const bizId = updated.result_summary?.business_id as number | undefined;
          await refreshBusinesses(bizId);
        } else if (updated.status === "failed" && updated.error_message) {
          setError(updated.error_message);
        }
      } catch (err) {
        setError(err);
      }
    }, 1500);
    return () => window.clearInterval(timer);
  }, [job, refreshBusinesses]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setJob(null);
    setSubmitting(true);
    try {
      const res = await api.analyzeBusiness({
        website_url: websiteUrl.trim(),
        business_name: businessName.trim() || undefined,
        industry_hint: industryHint.trim() || undefined,
        location_hint: locationHint.trim() || undefined,
        use_playwright: usePlaywright,
        run_async: runAsync,
      });
      if (res.mode === "async") {
        const initial = await api.getJobStatus(res.job_id);
        setJob(initial);
      } else {
        await refreshBusinesses(res.business.id);
        navigate("/website-analysis");
      }
    } catch (err) {
      setError(err);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          New Business Website Analysis
        </h1>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          Enter any public business website URL. Our Website Research and Business Intelligence agents
          safely crawl public pages and separate extracted facts from AI assumptions.
        </p>
      </div>

      <ErrorAlert error={error} />

      <form onSubmit={handleSubmit} className="card-surface space-y-5 p-6">
        <div>
          <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
            Business Website URL *
          </label>
          <div className="relative">
            <Globe className="absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              type="text"
              required
              value={websiteUrl}
              onChange={(e) => setWebsiteUrl(e.target.value)}
              placeholder="https://example.com"
              className="input-field pl-10"
            />
          </div>
          <p className="mt-1.5 flex items-center gap-1.5 text-xs text-slate-500">
            <Shield className="h-3.5 w-3.5 text-emerald-500" />
            SSRF-protected: private networks, localhost, and metadata endpoints are blocked. Robots.txt is respected.
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
              Business Name (Optional)
            </label>
            <input
              type="text"
              value={businessName}
              onChange={(e) => setBusinessName(e.target.value)}
              placeholder="Auto-detected if blank"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
              Industry Hint (Optional)
            </label>
            <input
              type="text"
              value={industryHint}
              onChange={(e) => setIndustryHint(e.target.value)}
              placeholder="e.g., B2B SaaS, Specialty Coffee"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
              Location / Market (Optional)
            </label>
            <input
              type="text"
              value={locationHint}
              onChange={(e) => setLocationHint(e.target.value)}
              placeholder="e.g., Austin, TX / Global"
              className="input-field"
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-6 pt-1 text-sm">
          <label className="flex items-center gap-2 text-slate-700 dark:text-slate-300">
            <input
              type="checkbox"
              checked={usePlaywright}
              onChange={(e) => setUsePlaywright(e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 text-brand-600"
            />
            Use Playwright JS browser rendering (when enabled on server)
          </label>
          <label className="flex items-center gap-2 text-slate-700 dark:text-slate-300">
            <input
              type="checkbox"
              checked={runAsync}
              onChange={(e) => setRunAsync(e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 text-brand-600"
            />
            Run asynchronously with live agent progress tracking
          </label>
        </div>

        <button type="submit" disabled={submitting} className="btn-primary w-full sm:w-auto">
          {submitting ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" /> Starting Analysis...
            </>
          ) : (
            <>
              <Bot className="h-4 w-4" /> Analyze Website
            </>
          )}
        </button>
      </form>

      {job && (
        <div className="card-surface space-y-4 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Background Job Progress
              </p>
              <p className="text-base font-semibold text-slate-900 dark:text-white">
                {job.current_stage} ({job.progress_percent}%)
              </p>
            </div>
            {job.status === "completed" ? (
              <button
                type="button"
                onClick={() => navigate("/website-analysis")}
                className="btn-primary"
              >
                <CheckCircle2 className="h-4 w-4" /> View Analysis Results
              </button>
            ) : job.status === "running" || job.status === "pending" ? (
              <Loader2 className="h-5 w-5 animate-spin text-brand-500" />
            ) : null}
          </div>

          <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
            <div
              className="h-full rounded-full bg-brand-600 transition-all duration-300"
              style={{ width: `${job.progress_percent}%` }}
            />
          </div>

          <div className="max-h-48 space-y-2 overflow-y-auto rounded-xl bg-slate-50 p-3 text-xs dark:bg-slate-950">
            {job.logs.map((entry, idx) => (
              <div key={idx} className="flex items-start gap-2 text-slate-700 dark:text-slate-300">
                <span className="font-mono text-[11px] text-slate-400">
                  {new Date(entry.timestamp).toLocaleTimeString()}
                </span>
                <span className="font-semibold text-brand-600 dark:text-brand-400">
                  [{entry.stage}]
                </span>
                <span>{entry.message}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

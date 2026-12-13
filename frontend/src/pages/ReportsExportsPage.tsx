import { useEffect, useState } from "react";
import { Download, FileDown, Loader2, Sparkles } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { GeneratedReport } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function ReportsExportsPage() {
  const { selectedBusinessId, selectedStrategyId } = useWorkspace();
  const [reports, setReports] = useState<GeneratedReport[]>([]);
  const [customTitle, setCustomTitle] = useState("");
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const load = async () => {
    try {
      const res = await api.listReports();
      setReports(res);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const handleGenerate = async () => {
    if (!selectedBusinessId) return;
    setError(null);
    setGenerating(true);
    try {
      const created = await api.generateReport({
        business_id: selectedBusinessId,
        strategy_id: selectedStrategyId ?? undefined,
        title: customTitle.trim() || undefined,
      });
      setReports((prev) => [created, ...prev]);
      setCustomTitle("");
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
            Executive PDF Reports & Exports
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Compile business analysis, competitor benchmarking, personas, channel strategies, SEO, budget charts, and 30-day calendars into a downloadable PDF.
          </p>
        </div>
      </div>

      <ErrorAlert error={error} />

      {selectedBusinessId && (
        <div className="card-surface flex flex-wrap gap-3 p-5">
          <input
            type="text"
            value={customTitle}
            onChange={(e) => setCustomTitle(e.target.value)}
            placeholder="Optional custom report title..."
            className="input-field flex-1"
          />
          <button type="button" onClick={handleGenerate} disabled={generating} className="btn-primary">
            {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Generate PDF Report
          </button>
        </div>
      )}

      {reports.length === 0 ? (
        <EmptyState
          icon={<FileDown className="h-6 w-6" />}
          title="No PDF Reports Generated Yet"
          description={
            selectedBusinessId
              ? "Click 'Generate PDF Report' above to export your current business intelligence dossier."
              : "Analyze a business website first, then generate a downloadable executive PDF report."
          }
          actionLabel={!selectedBusinessId ? "Analyze Website" : undefined}
          actionTo={!selectedBusinessId ? "/analyze" : undefined}
        />
      ) : (
        <div className="space-y-4">
          {reports.map((rep) => (
            <div
              key={rep.id}
              className="card-surface flex flex-wrap items-center justify-between gap-4 p-5"
            >
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  {rep.title}
                </h3>
                <p className="mt-1 text-xs text-slate-500">
                  File: {rep.file_name} • Created {new Date(rep.created_at).toLocaleString()}
                </p>
              </div>
              <button
                type="button"
                onClick={() => api.downloadReportBlob(rep.id, rep.file_name)}
                className="btn-primary"
              >
                <Download className="h-4 w-4" /> Download PDF
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

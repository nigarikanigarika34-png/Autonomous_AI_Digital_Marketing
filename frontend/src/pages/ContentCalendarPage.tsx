import { useEffect, useMemo, useState } from "react";
import { CalendarDays, Download, Edit3, Loader2, RefreshCw, Sparkles, X } from "lucide-react";
import { api } from "../services/api";
import { useWorkspace } from "../context/WorkspaceContext";
import type { ContentCalendarItem } from "../types";
import { EmptyState } from "../components/EmptyState";
import { ErrorAlert } from "../components/ErrorAlert";

export function ContentCalendarPage() {
  const { selectedStrategyId } = useWorkspace();
  const [items, setItems] = useState<ContentCalendarItem[]>([]);
  const [platformFilter, setPlatformFilter] = useState("ALL");
  const [formatFilter, setFormatFilter] = useState("ALL");
  const [generating, setGenerating] = useState(false);
  const [editingItem, setEditingItem] = useState<ContentCalendarItem | null>(null);
  const [regeneratingId, setRegeneratingId] = useState<number | null>(null);
  const [error, setError] = useState<unknown>(null);

  const load = async (strategyId: number) => {
    try {
      const res = await api.getContentCalendar(strategyId);
      setItems(res);
    } catch (err) {
      setError(err);
    }
  };

  useEffect(() => {
    if (selectedStrategyId) void load(selectedStrategyId);
    else setItems([]);
  }, [selectedStrategyId]);

  const platforms = useMemo(
    () => ["ALL", ...Array.from(new Set(items.map((i) => i.platform)))],
    [items]
  );
  const formats = useMemo(
    () => ["ALL", ...Array.from(new Set(items.map((i) => i.content_format)))],
    [items]
  );

  const filtered = items.filter(
    (i) =>
      (platformFilter === "ALL" || i.platform === platformFilter) &&
      (formatFilter === "ALL" || i.content_format === formatFilter)
  );

  if (!selectedStrategyId) {
    return (
      <EmptyState
        icon={<CalendarDays className="h-6 w-6" />}
        title="Generate a Marketing Strategy First"
        description="A 30-day content calendar is anchored to an active marketing strategy."
        actionLabel="Go to Social Strategy"
        actionTo="/social-strategy"
      />
    );
  }

  const handleGenerate = async () => {
    setError(null);
    setGenerating(true);
    try {
      const res = await api.generateContentCalendar({
        strategy_id: selectedStrategyId,
        days: 30,
      });
      setItems(res);
    } catch (err) {
      setError(err);
    } finally {
      setGenerating(false);
    }
  };

  const handleSaveEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingItem) return;
    try {
      const updated = await api.updateContentCalendarItem(editingItem.id, {
        platform: editingItem.platform,
        content_theme: editingItem.content_theme,
        content_topic: editingItem.content_topic,
        content_format: editingItem.content_format,
        caption: editingItem.caption,
        hashtags: editingItem.hashtags,
        call_to_action: editingItem.call_to_action,
      });
      setItems((prev) => prev.map((x) => (x.id === updated.id ? updated : x)));
      setEditingItem(null);
    } catch (err) {
      setError(err);
    }
  };

  const handleRegenerateDay = async (id: number) => {
    setError(null);
    setRegeneratingId(id);
    try {
      const updated = await api.regenerateContentCalendarItem(id);
      setItems((prev) => prev.map((x) => (x.id === updated.id ? updated : x)));
    } catch (err) {
      setError(err);
    } finally {
      setRegeneratingId(null);
    }
  };

  const handleExportCsv = () => {
    const headers = [
      "Day",
      "Date",
      "Platform",
      "Format",
      "Theme",
      "Topic",
      "Caption",
      "Hashtags",
      "CTA",
      "Objective",
      "Target Audience",
    ];
    const escapeCsv = (val: string) => `"${val.replace(/"/g, '""')}"`;
    const rows = filtered.map((i) =>
      [
        String(i.day_number),
        i.scheduled_date,
        i.platform,
        i.content_format,
        i.content_theme,
        i.content_topic,
        i.caption,
        i.hashtags.join(" "),
        i.call_to_action,
        i.marketing_objective,
        i.target_audience,
      ]
        .map(escapeCsv)
        .join(",")
    );
    const csv = [headers.join(","), ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `content_calendar_strategy_${selectedStrategyId}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            30-Day Content Calendar
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Non-repetitive multi-format posts across Reels, Carousels, Stories, LinkedIn, Facebook, and Blogs.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {items.length > 0 && (
            <button type="button" onClick={handleExportCsv} className="btn-secondary">
              <Download className="h-4 w-4" /> Export CSV
            </button>
          )}
          <button type="button" onClick={handleGenerate} disabled={generating} className="btn-primary">
            {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            {items.length > 0 ? "Regenerate 30 Days" : "Generate 30-Day Calendar"}
          </button>
        </div>
      </div>

      <ErrorAlert error={error} />

      {items.length > 0 && (
        <div className="card-surface flex flex-wrap items-center gap-4 p-4">
          <div className="flex items-center gap-2 text-xs">
            <span className="font-semibold text-slate-500">Platform:</span>
            <select
              value={platformFilter}
              onChange={(e) => setPlatformFilter(e.target.value)}
              className="input-field w-auto py-1.5"
            >
              {platforms.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <span className="font-semibold text-slate-500">Format:</span>
            <select
              value={formatFilter}
              onChange={(e) => setFormatFilter(e.target.value)}
              className="input-field w-auto py-1.5"
            >
              {formats.map((f) => (
                <option key={f} value={f}>
                  {f}
                </option>
              ))}
            </select>
          </div>
          <span className="ml-auto text-xs font-medium text-slate-500">
            Showing {filtered.length} of {items.length} entries
          </span>
        </div>
      )}

      {items.length === 0 ? (
        <EmptyState
          icon={<CalendarDays className="h-6 w-6" />}
          title="No Content Calendar Generated Yet"
          description="Generate a 30-day calendar tailored to your strategy, personas, and channels."
          actionLabel="Generate 30-Day Calendar"
          onAction={handleGenerate}
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {filtered.map((item) => (
            <div key={item.id} className="card-surface flex flex-col justify-between p-5">
              <div className="space-y-2.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-bold text-brand-600 dark:text-brand-400">
                    Day {item.day_number} • {item.scheduled_date}
                  </span>
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                    {item.platform}
                  </span>
                </div>
                <div className="flex items-center gap-2 text-[11px] font-medium text-slate-500">
                  <span className="rounded bg-indigo-50 px-2 py-0.5 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">
                    {item.content_format}
                  </span>
                  <span>{item.content_theme}</span>
                </div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                  {item.content_topic}
                </h3>
                <p className="text-xs leading-relaxed text-slate-600 dark:text-slate-400">
                  {item.caption}
                </p>
                <p className="text-[11px] text-brand-600 dark:text-brand-400">
                  {item.hashtags.join(" ")}
                </p>
                <p className="text-[11px] text-slate-500">
                  <b>CTA:</b> {item.call_to_action} • <b>Goal:</b> {item.marketing_objective}
                </p>
              </div>

              <div className="mt-4 flex gap-2 border-t border-slate-200 pt-3 dark:border-slate-800">
                <button
                  type="button"
                  onClick={() => setEditingItem(item)}
                  className="btn-secondary flex-1 py-1.5 text-xs"
                >
                  <Edit3 className="h-3.5 w-3.5" /> Edit
                </button>
                <button
                  type="button"
                  onClick={() => handleRegenerateDay(item.id)}
                  disabled={regeneratingId === item.id}
                  className="btn-secondary flex-1 py-1.5 text-xs"
                >
                  {regeneratingId === item.id ? (
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                  ) : (
                    <RefreshCw className="h-3.5 w-3.5" />
                  )}
                  Regenerate
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {editingItem && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4">
          <form
            onSubmit={handleSaveEdit}
            className="card-surface w-full max-w-lg space-y-4 p-6"
          >
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                Edit Day {editingItem.day_number} Post
              </h3>
              <button
                type="button"
                onClick={() => setEditingItem(null)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <input
                value={editingItem.platform}
                onChange={(e) =>
                  setEditingItem({ ...editingItem, platform: e.target.value })
                }
                placeholder="Platform"
                className="input-field"
              />
              <input
                value={editingItem.content_format}
                onChange={(e) =>
                  setEditingItem({ ...editingItem, content_format: e.target.value })
                }
                placeholder="Format"
                className="input-field"
              />
            </div>
            <input
              value={editingItem.content_topic}
              onChange={(e) =>
                setEditingItem({ ...editingItem, content_topic: e.target.value })
              }
              placeholder="Topic"
              className="input-field"
            />
            <textarea
              rows={4}
              value={editingItem.caption}
              onChange={(e) =>
                setEditingItem({ ...editingItem, caption: e.target.value })
              }
              className="input-field"
            />
            <input
              value={editingItem.call_to_action}
              onChange={(e) =>
                setEditingItem({ ...editingItem, call_to_action: e.target.value })
              }
              placeholder="Call to action"
              className="input-field"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setEditingItem(null)}
                className="btn-secondary"
              >
                Cancel
              </button>
              <button type="submit" className="btn-primary">
                Save Changes
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}

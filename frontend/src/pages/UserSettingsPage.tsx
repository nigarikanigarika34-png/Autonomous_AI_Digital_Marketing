import React, { useEffect, useState } from "react";
import { CheckCircle2, KeyRound, Save } from "lucide-react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import type { UserSettings } from "../types";
import { ErrorAlert } from "../components/ErrorAlert";

export function UserSettingsPage() {
  const { refreshUser } = useAuth();
  const { setTheme } = useTheme();
  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [fullName, setFullName] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [provider, setProvider] = useState("gemini");
  const [model, setModel] = useState("");
  const [themePref, setThemePref] = useState<"light" | "dark">("dark");
  const [geminiKey, setGeminiKey] = useState("");
  const [anthropicKey, setAnthropicKey] = useState("");
  const [openaiKey, setOpenaiKey] = useState("");
  const [saving, setSaving] = useState(false);
  const [savedNotice, setSavedNotice] = useState(false);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    api
      .getSettings()
      .then((data) => {
        setSettings(data);
        setFullName(data.full_name);
        setCompanyName(data.company_name || "");
        setProvider(data.preferred_ai_provider);
        setModel(data.preferred_model || "");
        setThemePref(data.theme_preference);
      })
      .catch(setError);
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSavedNotice(false);
    setSaving(true);
    try {
      const payload: Record<string, unknown> = {
        full_name: fullName,
        company_name: companyName,
        preferred_ai_provider: provider,
        preferred_model: model,
        theme_preference: themePref,
      };
      if (geminiKey.trim()) payload.gemini_api_key = geminiKey.trim();
      if (anthropicKey.trim()) payload.anthropic_api_key = anthropicKey.trim();
      if (openaiKey.trim()) payload.openai_api_key = openaiKey.trim();

      const updated = await api.updateSettings(payload);
      setSettings(updated);
      setTheme(updated.theme_preference);
      setGeminiKey("");
      setAnthropicKey("");
      setOpenaiKey("");
      await refreshUser();
      setSavedNotice(true);
    } catch (err) {
      setError(err);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          User & AI Provider Settings
        </h1>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          Configure your profile, active AI provider (Gemini primary, Claude, or OpenAI), encrypted server-side keys, and theme.
        </p>
      </div>

      <ErrorAlert error={error} />

      {savedNotice && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-300">
          <CheckCircle2 className="h-4 w-4" /> Settings saved securely.
        </div>
      )}

      <form onSubmit={handleSave} className="card-surface space-y-6 p-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-500">Full Name</label>
            <input
              type="text"
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-500">Company</label>
            <input
              type="text"
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              className="input-field"
            />
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-500">
              AI Provider
            </label>
            <select
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
              className="input-field"
            >
              <option value="gemini">Google Gemini (Primary)</option>
              <option value="anthropic">Anthropic Claude</option>
              <option value="openai">OpenAI</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-500">
              Model Override (Optional)
            </label>
            <input
              type="text"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder="e.g., gemini-3.7-flash"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-500">
              UI Theme
            </label>
            <select
              value={themePref}
              onChange={(e) => setThemePref(e.target.value as "light" | "dark")}
              className="input-field"
            >
              <option value="dark">Dark Mode</option>
              <option value="light">Light Mode</option>
            </select>
          </div>
        </div>

        <div className="space-y-4 rounded-xl border border-slate-200 p-4 dark:border-slate-800">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
            <KeyRound className="h-4 w-4 text-brand-500" />
            Server-Side Encrypted API Keys (Never exposed to browser)
          </div>
          <p className="text-xs text-slate-500">
            Leave blank to keep existing keys or use server environment defaults.
          </p>

          <div>
            <label className="mb-1 flex items-center justify-between text-xs font-semibold text-slate-500">
              <span>Gemini API Key</span>
              <span className="text-[11px]">
                {settings?.has_gemini_key || settings?.server_has_gemini_key
                  ? "Configured ✓"
                  : "Not configured"}
              </span>
            </label>
            <input
              type="password"
              value={geminiKey}
              onChange={(e) => setGeminiKey(e.target.value)}
              placeholder="Enter new Gemini API key to store encrypted"
              className="input-field"
            />
          </div>

          <div>
            <label className="mb-1 flex items-center justify-between text-xs font-semibold text-slate-500">
              <span>Anthropic Claude API Key</span>
              <span className="text-[11px]">
                {settings?.has_anthropic_key || settings?.server_has_anthropic_key
                  ? "Configured ✓"
                  : "Not configured"}
              </span>
            </label>
            <input
              type="password"
              value={anthropicKey}
              onChange={(e) => setAnthropicKey(e.target.value)}
              placeholder="Enter Anthropic API key"
              className="input-field"
            />
          </div>

          <div>
            <label className="mb-1 flex items-center justify-between text-xs font-semibold text-slate-500">
              <span>OpenAI API Key</span>
              <span className="text-[11px]">
                {settings?.has_openai_key || settings?.server_has_openai_key
                  ? "Configured ✓"
                  : "Not configured"}
              </span>
            </label>
            <input
              type="password"
              value={openaiKey}
              onChange={(e) => setOpenaiKey(e.target.value)}
              placeholder="Enter OpenAI API key"
              className="input-field"
            />
          </div>
        </div>

        <button type="submit" disabled={saving} className="btn-primary">
          <Save className="h-4 w-4" /> {saving ? "Saving..." : "Save Settings"}
        </button>
      </form>
    </div>
  );
}

import { AlertTriangle, KeyRound } from "lucide-react";
import { Link } from "react-router-dom";
import { ApiError } from "../services/api";

export function ErrorAlert({ error }: { error: unknown }) {
  if (!error) return null;

  const isApiKeyMissing =
    error instanceof ApiError && error.code === "API_KEY_MISSING";
  const message =
    error instanceof Error ? error.message : String(error);

  return (
    <div className="rounded-xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900 dark:border-amber-800/80 dark:bg-amber-950/50 dark:text-amber-200">
      <div className="flex items-start gap-3">
        {isApiKeyMissing ? (
          <KeyRound className="mt-0.5 h-5 w-5 shrink-0 text-amber-600 dark:text-amber-400" />
        ) : (
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600 dark:text-amber-400" />
        )}
        <div className="flex-1 space-y-1">
          <p className="font-semibold">
            {isApiKeyMissing
              ? "AI Provider API Key Required"
              : "Action Could Not Be Completed"}
          </p>
          <p>{message}</p>
          {isApiKeyMissing && (
            <p className="pt-1">
              <Link
                to="/settings"
                className="font-semibold underline hover:text-amber-700 dark:hover:text-amber-100"
              >
                Open User Settings to configure Gemini, Claude, or OpenAI →
              </Link>
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

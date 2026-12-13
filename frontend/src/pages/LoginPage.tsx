import React, { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AlertTriangle, Bot, Home } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { ErrorAlert } from "../components/ErrorAlert";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<unknown>(null);
  const [warningMessage, setWarningMessage] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const warningDialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = warningDialogRef.current;
    if (!dialog) return;
    if (warningMessage && !dialog.open) {
      dialog.showModal();
    } else if (!warningMessage && dialog.open) {
      dialog.close();
    }
  }, [warningMessage]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const trimmedEmail = email.trim();
    if (!trimmedEmail || !password) {
      const msg = "Please enter both your email address and password before signing in.";
      setError(msg);
      setWarningMessage(msg);
      return;
    }
    setSubmitting(true);
    try {
      await login(trimmedEmail, password);
      navigate("/dashboard");
    } catch (err) {
      setError(err);
      setWarningMessage(
        err instanceof Error ? err.message : "Invalid email or password. Please try again."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4 dark:bg-slate-950">
      <div className="card-surface w-full max-w-md p-8">
        <div className="mb-5 flex items-center justify-between">
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 transition hover:text-brand-600 dark:text-slate-400 dark:hover:text-brand-400"
          >
            <Home className="h-4 w-4" />
            <span>Home</span>
          </Link>
        </div>

        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-600 text-white">
            <Bot className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900 dark:text-white">Sign In</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Autonomous AI Digital Marketing Strategist
            </p>
          </div>
        </div>

        <ErrorAlert error={error} />

        <form noValidate onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
              Email Address
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="strategist@company.com"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
              Password
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="input-field"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full">
            {submitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-600 dark:text-slate-400">
          Need an account?{" "}
          <Link to="/register" className="font-semibold text-brand-600 hover:underline dark:text-brand-400">
            Create one
          </Link>
        </p>
      </div>

      <dialog
        ref={warningDialogRef}
        aria-labelledby="login-warning-title"
        onClose={() => setWarningMessage(null)}
        className="m-auto w-[min(92vw,26rem)] rounded-2xl border border-slate-200 bg-white p-6 text-slate-900 shadow-2xl dark:border-slate-800 dark:bg-slate-900 dark:text-slate-100"
      >
        <div className="flex items-start gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-amber-100 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400">
            <AlertTriangle className="h-5 w-5" aria-hidden="true" />
          </div>
          <div className="space-y-1.5">
            <h1 id="login-warning-title" className="text-base font-bold">
              Login Warning
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              {warningMessage}
            </p>
          </div>
        </div>
        <div className="mt-6 flex justify-end">
          <button
            type="button"
            autoFocus
            onClick={() => setWarningMessage(null)}
            className="btn-primary"
          >
            OK, Try Again
          </button>
        </div>
      </dialog>
    </div>
  );
}

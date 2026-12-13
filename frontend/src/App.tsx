import React, { useEffect, useRef, useState } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { subscribeActionLoading } from "./services/api";
import { ThemeProvider } from "./context/ThemeContext";
import { WorkspaceProvider } from "./context/WorkspaceContext";
import { AppShell } from "./components/AppShell";
import { LandingPage } from "./pages/LandingPage";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { DashboardPage } from "./pages/DashboardPage";
import { NewAnalysisPage } from "./pages/NewAnalysisPage";
import { WebsiteAnalysisPage } from "./pages/WebsiteAnalysisPage";
import { CompetitorIntelligencePage } from "./pages/CompetitorIntelligencePage";
import { BrandPositioningPage } from "./pages/BrandPositioningPage";
import { CustomerPersonasPage } from "./pages/CustomerPersonasPage";
import { SocialStrategyPage } from "./pages/SocialStrategyPage";
import { ContentCalendarPage } from "./pages/ContentCalendarPage";
import { SEOIntelligencePage } from "./pages/SEOIntelligencePage";
import { CampaignPlannerPage } from "./pages/CampaignPlannerPage";
import { StrategyEvaluationPage } from "./pages/StrategyEvaluationPage";
import { ReportsExportsPage } from "./pages/ReportsExportsPage";
import { UserSettingsPage } from "./pages/UserSettingsPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-600 border-t-transparent" />
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function GlobalLoadingPopup() {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [activeCount, setActiveCount] = useState(0);

  useEffect(() => subscribeActionLoading(setActiveCount), []);

  const isOpen = activeCount > 0;

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    dialog.setAttribute("closedby", "none");
    if (isOpen && !dialog.open) {
      dialog.showModal();
    } else if (!isOpen && dialog.open) {
      dialog.close();
    }
  }, [isOpen]);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="global-loading-title"
      onCancel={(e) => e.preventDefault()}
      className="m-auto w-[min(92vw,24rem)] rounded-2xl border border-slate-200 bg-white p-6 text-slate-900 shadow-2xl dark:border-slate-800 dark:bg-slate-900 dark:text-slate-100"
    >
      <div className="flex flex-col items-center gap-3 text-center">
        <div className="flex h-12 w-12 items-center justify-center rounded-full bg-brand-50 text-brand-600 dark:bg-brand-950/60 dark:text-brand-400">
          <Loader2 className="h-6 w-6 animate-spin" aria-hidden="true" />
        </div>
        <h1 id="global-loading-title" className="text-base font-semibold">
          Please wait a few minutes...
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Processing your request. Please do not close or refresh this page.
        </p>
      </div>
    </dialog>
  );
}

export function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <WorkspaceProvider>
          <GlobalLoadingPopup />
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              <Route
                element={
                  <ProtectedRoute>
                    <AppShell />
                  </ProtectedRoute>
                }
              >
                <Route path="/dashboard" element={<DashboardPage />} />
                <Route path="/analyze" element={<NewAnalysisPage />} />
                <Route path="/website-analysis" element={<WebsiteAnalysisPage />} />
                <Route path="/competitors" element={<CompetitorIntelligencePage />} />
                <Route path="/brand-positioning" element={<BrandPositioningPage />} />
                <Route path="/personas" element={<CustomerPersonasPage />} />
                <Route path="/social-strategy" element={<SocialStrategyPage />} />
                <Route path="/content-calendar" element={<ContentCalendarPage />} />
                <Route path="/seo" element={<SEOIntelligencePage />} />
                <Route path="/campaigns" element={<CampaignPlannerPage />} />
                <Route path="/evaluation" element={<StrategyEvaluationPage />} />
                <Route path="/reports" element={<ReportsExportsPage />} />
                <Route path="/settings" element={<UserSettingsPage />} />
              </Route>

              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </WorkspaceProvider>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;

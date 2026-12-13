import { useEffect, useRef, useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  AlertTriangle,
  Award,
  BarChart3,
  Bot,
  CalendarDays,
  Compass,
  FileDown,
  Globe,
  Home,
  LayoutDashboard,
  LogOut,
  Megaphone,
  Menu,
  Moon,
  PlusCircle,
  Search,
  Settings,
  Share2,
  Sun,
  Swords,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { useWorkspace } from "../context/WorkspaceContext";

const NAV_ITEMS = [
  { to: "/", label: "Home", icon: Home },
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/analyze", label: "New Business Analysis", icon: PlusCircle },
  { to: "/website-analysis", label: "Website Analysis", icon: Globe },
  { to: "/competitors", label: "Competitor Intelligence", icon: Swords },
  { to: "/brand-positioning", label: "Brand Positioning", icon: Compass },
  { to: "/personas", label: "Customer Personas", icon: Users },
  { to: "/social-strategy", label: "Social Media Strategy", icon: Share2 },
  { to: "/content-calendar", label: "Content Calendar", icon: CalendarDays },
  { to: "/seo", label: "SEO Intelligence", icon: Search },
  { to: "/campaigns", label: "Campaign Planner", icon: Megaphone },
  { to: "/evaluation", label: "Strategy Evaluation", icon: Award },
  { to: "/reports", label: "Reports & Exports", icon: FileDown },
  { to: "/settings", label: "User Settings", icon: Settings },
];

export function AppShell() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const {
    businesses,
    selectedBusinessId,
    setSelectedBusinessId,
    strategies,
    selectedStrategyId,
    setSelectedStrategyId,
  } = useWorkspace();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [logoutConfirmOpen, setLogoutConfirmOpen] = useState(false);
  const logoutDialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = logoutDialogRef.current;
    if (!dialog) return;
    if (logoutConfirmOpen && !dialog.open) {
      dialog.showModal();
    } else if (!logoutConfirmOpen && dialog.open) {
      dialog.close();
    }
  }, [logoutConfirmOpen]);

  const handleLogoutClick = () => {
    setLogoutConfirmOpen(true);
  };

  const handleConfirmLogout = () => {
    setLogoutConfirmOpen(false);
    logout();
    navigate("/login");
  };

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      {/* Mobile backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-slate-950/60 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-slate-200 bg-white transition-transform dark:border-slate-800 dark:bg-slate-900 lg:static lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-200 px-5 dark:border-slate-800">
          <Link to="/dashboard" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600 text-white shadow-sm">
              <Bot className="h-5 w-5" />
            </div>
            <div>
              <p className="text-sm font-bold leading-tight text-slate-900 dark:text-white">
                StratAI
              </p>
              <p className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
                Marketing Strategist
              </p>
            </div>
          </Link>
          <button
            type="button"
            className="rounded-lg p-1 text-slate-500 lg:hidden"
            onClick={() => setSidebarOpen(false)}
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                    isActive
                      ? "bg-brand-50 text-brand-700 dark:bg-brand-900/40 dark:text-brand-300"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800/70 dark:hover:text-slate-100"
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 p-4 dark:border-slate-800">
          <div className="flex items-center justify-between">
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold text-slate-900 dark:text-white">
                {user?.full_name}
              </p>
              <p className="truncate text-xs text-slate-500 dark:text-slate-400">
                {user?.email}
              </p>
            </div>
            <button
              type="button"
              onClick={handleLogoutClick}
              title="Sign out"
              className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-rose-600 dark:hover:bg-slate-800"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white/90 px-4 py-3 backdrop-blur dark:border-slate-800 dark:bg-slate-900/90 lg:px-8">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 dark:border-slate-700 dark:text-slate-300 lg:hidden"
            >
              <Menu className="h-5 w-5" />
            </button>

            <div className="flex flex-wrap items-center gap-2">
              <div className="flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 dark:border-slate-700 dark:bg-slate-950">
                <BarChart3 className="h-4 w-4 text-brand-500" />
                <select
                  value={selectedBusinessId ?? ""}
                  onChange={(e) =>
                    setSelectedBusinessId(e.target.value ? Number(e.target.value) : null)
                  }
                  aria-label="Active Business"
                  className="bg-transparent text-xs font-semibold text-slate-800 focus:outline-none dark:text-slate-200"
                >
                  {businesses.length === 0 ? (
                    <option value="">No analyzed businesses yet</option>
                  ) : (
                    businesses.map((b) => (
                      <option key={b.id} value={b.id} className="dark:bg-slate-900">
                        {b.name}
                      </option>
                    ))
                  )}
                </select>
              </div>

              {strategies.length > 0 && (
                <div className="flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 dark:border-slate-700 dark:bg-slate-950">
                  <Compass className="h-4 w-4 text-emerald-500" />
                  <select
                    value={selectedStrategyId ?? ""}
                    onChange={(e) =>
                      setSelectedStrategyId(e.target.value ? Number(e.target.value) : null)
                    }
                    aria-label="Active Strategy"
                    className="max-w-[220px] truncate bg-transparent text-xs font-semibold text-slate-800 focus:outline-none dark:text-slate-200"
                  >
                    {strategies.map((s) => (
                      <option key={s.id} value={s.id} className="dark:bg-slate-900">
                        {s.title}
                      </option>
                    ))}
                  </select>
                </div>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Link to="/" className="btn-secondary text-xs">
              <Home className="h-4 w-4" />
              <span>Home</span>
            </Link>
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="rounded-xl border border-slate-200 p-2 text-slate-600 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            <Link to="/analyze" className="btn-primary text-xs">
              <PlusCircle className="h-4 w-4" />
              <span className="hidden sm:inline">Analyze Website</span>
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-8">
          <div className="mx-auto max-w-7xl">
            <Outlet />
          </div>
        </main>
      </div>

      <dialog
        ref={logoutDialogRef}
        aria-labelledby="logout-warning-title"
        onClose={() => setLogoutConfirmOpen(false)}
        className="m-auto w-[min(92vw,26rem)] rounded-2xl border border-slate-200 bg-white p-6 text-slate-900 shadow-2xl dark:border-slate-800 dark:bg-slate-900 dark:text-slate-100"
      >
        <div className="flex items-start gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-amber-100 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400">
            <AlertTriangle className="h-5 w-5" aria-hidden="true" />
          </div>
          <div className="space-y-1.5">
            <h1 id="logout-warning-title" className="text-base font-bold">
              Sign Out Warning
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Are you sure you want to log out? You will need to sign in again to access your workspace.
            </p>
          </div>
        </div>
        <div className="mt-6 flex justify-end gap-2">
          <button
            type="button"
            autoFocus
            onClick={() => setLogoutConfirmOpen(false)}
            className="btn-secondary"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={handleConfirmLogout}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-rose-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-rose-700"
          >
            Yes, Sign Out
          </button>
        </div>
      </dialog>
    </div>
  );
}

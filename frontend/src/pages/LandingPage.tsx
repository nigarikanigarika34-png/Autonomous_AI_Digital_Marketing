import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  Bot,
  CalendarDays,
  Compass,
  FileDown,
  Globe,
  Linkedin,
  Mail,
  Search,
  ShieldCheck,
  Swords,
  Users,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

const FEATURES = [
  {
    icon: Globe,
    title: "Website Analysis Engine",
    desc: "SSRF-protected crawler extracts products, pricing, messaging, and structure while separating verified facts from AI assumptions.",
  },
  {
    icon: Swords,
    title: "Competitor Intelligence & Comparison",
    desc: "Discover industry rivals, audit their positioning, and generate differentiated strategies comparing two businesses side by side.",
  },
  {
    icon: Compass,
    title: "Brand Positioning & Personas",
    desc: "SWOT strengths, gaps, USPs, and customer personas with explicit estimation transparency.",
  },
  {
    icon: Users,
    title: "Channel-Specific Strategies",
    desc: "Dedicated playbooks for Instagram, Facebook, LinkedIn, and Google Search/Ads with organic and paid tracks kept separate.",
  },
  {
    icon: CalendarDays,
    title: "30-Day Content Calendar",
    desc: "Non-repetitive Reels, Carousels, Stories, LinkedIn, Facebook, and Blog plans with inline editing and CSV export.",
  },
  {
    icon: Search,
    title: "SEO & Campaign Budget Planner",
    desc: "Keyword intent clusters without fabricated metrics, deterministic budget math, 8-dimension evaluation, and PDF report exports.",
  },
];

export function LandingPage() {
  const { user } = useAuth();
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <header className="border-b border-slate-200/80 bg-white/80 backdrop-blur dark:border-slate-800 dark:bg-slate-950/80">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600 text-white">
              <Bot className="h-5 w-5" />
            </div>
            <span className="text-base font-bold tracking-tight">
              Autonomous AI Digital Marketing Strategist
            </span>
          </div>
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={toggleTheme}
              className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-medium dark:border-slate-800"
            >
              {theme === "dark" ? "Light Mode" : "Dark Mode"}
            </button>
            {user ? (
              <Link to="/dashboard" className="btn-primary">
                Open Dashboard <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn-secondary">
                  Sign In
                </Link>
                <Link to="/register" className="btn-primary">
                  Get Started <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 pb-16 pt-20 text-center">
        <div className="inline-flex items-center gap-2 rounded-full border border-brand-200 bg-brand-50 px-4 py-1.5 text-xs font-semibold text-brand-700 dark:border-brand-900 dark:bg-brand-950/70 dark:text-brand-300">
          <ShieldCheck className="h-4 w-4" />
          12-Agent Marketing Intelligence Architecture • Powered by Gemini, Claude & OpenAI
        </div>
        <h1 className="mx-auto mt-6 max-w-4xl text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-6xl">
          Turn Any Business URL Into a Complete, Evaluated Marketing Strategy
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600 dark:text-slate-400">
          Not a generic chatbot. An autonomous multi-agent strategist that crawls your site,
          benchmarks competitors, builds personas, maps 30-day calendars, plans budgets, evaluates
          strategy rigor, and exports boardroom-ready PDF reports.
        </p>
        <div className="mt-10 flex flex-wrap justify-center gap-4">
          <Link to={user ? "/analyze" : "/register"} className="btn-primary px-6 py-3 text-base">
            Launch Your Strategy <ArrowRight className="h-4 w-4" />
          </Link>
          <Link to="/login" className="btn-secondary px-6 py-3 text-base">
            Sign In to Workspace
          </Link>
        </div>

        <div className="mt-14 grid gap-4 text-left sm:grid-cols-3">
          <div className="card-surface p-5">
            <Award className="h-5 w-5 text-brand-500" />
            <p className="mt-2 font-semibold">Fact vs. Assumption Separation</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              Directly crawled website facts are isolated from AI-generated estimates and assumptions.
            </p>
          </div>
          <div className="card-surface p-5">
            <ShieldCheck className="h-5 w-5 text-emerald-500" />
            <p className="mt-2 font-semibold">SSRF & Robots.txt Safeguards</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              Public-internet-only crawling blocks private IPs, metadata endpoints, and respects robots.txt.
            </p>
          </div>
          <div className="card-surface p-5">
            <FileDown className="h-5 w-5 text-sky-500" />
            <p className="mt-2 font-semibold">Executive PDF Dossiers</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              Download formatted PDFs with charts, competitive comparisons, budgets, and 30-day calendars.
            </p>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-6 pb-24">
        <h2 className="text-center text-2xl font-bold text-slate-900 dark:text-white">
          Enterprise Marketing Intelligence Modules
        </h2>
        <div className="mt-8 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f) => {
            const Icon = f.icon;
            return (
              <div key={f.title} className="card-surface p-6">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-50 text-brand-600 dark:bg-brand-900/40 dark:text-brand-400">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 text-base font-semibold text-slate-900 dark:text-white">
                  {f.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-400">
                  {f.desc}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      <footer className="border-t border-slate-200 bg-white/80 dark:border-slate-800 dark:bg-slate-900/60">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-6 py-8 text-sm text-slate-600 dark:text-slate-400 sm:flex-row">
          <div className="font-semibold text-slate-900 dark:text-white">
            NIGARIKA T S
          </div>
          <div className="flex flex-wrap items-center justify-center gap-6">
            <a
              href="mailto:nigarikats@gmail.com"
              className="inline-flex items-center gap-2 transition hover:text-brand-600 dark:hover:text-brand-400"
            >
              <Mail className="h-4 w-4" aria-hidden="true" />
              <span>nigarikats@gmail.com</span>
            </a>
            <a
              href="https://www.linkedin.com/in/nigarika-t-s"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 transition hover:text-brand-600 dark:hover:text-brand-400"
            >
              <Linkedin className="h-4 w-4" aria-hidden="true" />
              <span>linkedin.com/in/nigarika-t-s</span>
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}

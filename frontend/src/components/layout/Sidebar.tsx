import React from "react";
import { Link, useLocation } from "react-router-dom";
import {
  ShieldAlert, LayoutDashboard, Database, PieChart, TableProperties,
  LineChart, AlertTriangle, SlidersHorizontal, Cpu, Activity,
  Bot, FileText, CheckCircle2
} from "lucide-react";

export const Sidebar: React.FC = () => {
  const location = useLocation();

  const navItems = [
    { label: "Overview & Pipeline", path: "/", icon: LayoutDashboard },
    { label: "Data Quality Engine", path: "/data-quality", icon: Database },
    { label: "Portfolio Intelligence", path: "/portfolio", icon: PieChart },
    { label: "Loan Risk Explorer", path: "/loans", icon: TableProperties },
    { label: "Risk & Calibration", path: "/risk-analysis", icon: LineChart },
    { label: "Anomaly Center", path: "/anomaly", icon: AlertTriangle },
    { label: "What-If Scenario Lab", path: "/scenarios", icon: SlidersHorizontal },
    { label: "Model Registry & Perf", path: "/models", icon: Cpu },
    { label: "Drift & Monitoring", path: "/monitoring", icon: Activity },
    { label: "Reviewer Copilot AI", path: "/reviewer", icon: Bot },
    { label: "Audit & Lineage Trail", path: "/audit", icon: FileText },
    { label: "System Health & Docs", path: "/health", icon: CheckCircle2 }
  ];

  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col justify-between shrink-0 h-screen sticky top-0">
      <div>
        <div className="p-5 border-b border-slate-800/80 flex items-center gap-3">
          <div className="h-9 w-9 rounded-lg bg-indigo-600/20 border border-indigo-500/40 flex items-center justify-center text-indigo-400 font-bold">
            <ShieldAlert className="w-5 h-5" />
          </div>
          <div>
            <h1 className="font-bold text-sm text-slate-100 tracking-tight">LPIE</h1>
            <p className="text-[10px] font-mono text-slate-400">Intain Risk Engine 2026</p>
          </div>
        </div>

        <nav className="p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium transition-colors ${
                  active
                    ? "bg-indigo-600/15 text-indigo-300 border border-indigo-500/30 font-semibold"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
                }`}
              >
                <Icon className={`w-4 h-4 ${active ? "text-indigo-400" : "text-slate-500"}`} />
                {item.label}
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="p-4 border-t border-slate-800/80 bg-slate-950/40">
        <div className="flex items-center justify-between text-[11px] font-mono text-slate-500">
          <span>Deterministic ML Core</span>
          <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse"></span>
        </div>
      </div>
    </aside>
  );
};

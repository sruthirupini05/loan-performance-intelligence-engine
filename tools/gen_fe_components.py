import os

# 1. frontend/src/components/ui/RiskBadge.tsx
with open("frontend/src/components/ui/RiskBadge.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
import { RiskBand } from "../../types";

interface Props {
  band: RiskBand | string;
  size?: "sm" | "md" | "lg";
}

export const RiskBadge: React.FC<Props> = ({ band, size = "md" }) => {
  const b = (band || "LOW").toUpperCase();
  
  const styles = {
    LOW: "bg-emerald-950/80 text-emerald-400 border-emerald-800/60",
    MEDIUM: "bg-amber-950/80 text-amber-400 border-amber-800/60",
    HIGH: "bg-orange-950/80 text-orange-400 border-orange-800/60",
    CRITICAL: "bg-rose-950/80 text-rose-400 border-rose-800/60"
  }[b] || "bg-slate-800 text-slate-300 border-slate-700";

  const sizeClass = {
    sm: "px-2 py-0.5 text-xs",
    md: "px-2.5 py-1 text-xs font-semibold",
    lg: "px-3 py-1.5 text-sm font-bold"
  }[size];

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-md border font-mono uppercase tracking-wider ${styles} ${sizeClass}`}>
      <span className="h-1.5 w-1.5 rounded-full bg-current animate-pulse"></span>
      {b}
    </span>
  );
};
''')

# 2. frontend/src/components/ui/AnomalyBadge.tsx
with open("frontend/src/components/ui/AnomalyBadge.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";

interface Props {
  flag: boolean;
  score?: number;
}

export const AnomalyBadge: React.FC<Props> = ({ flag, score }) => {
  if (flag) {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md border border-purple-800/80 bg-purple-950/70 text-purple-300 text-xs font-mono font-medium">
        <span>⚠️</span> OUTLIER {score !== undefined && `(${score.toFixed(2)})`}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md border border-slate-800 bg-slate-900/60 text-slate-400 text-xs font-mono">
      <span>✓</span> Normal
    </span>
  );
};
''')

# 3. frontend/src/components/ui/MetricCard.tsx
with open("frontend/src/components/ui/MetricCard.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";

interface Props {
  title: string;
  value: string | number;
  subtitle?: string;
  badge?: string;
  trend?: "up" | "down" | "neutral";
  icon?: React.ReactNode;
}

export const MetricCard: React.FC<Props> = ({ title, value, subtitle, badge, icon }) => {
  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-5 shadow-lg relative overflow-hidden backdrop-blur-sm">
      <div className="flex items-center justify-between text-slate-400 text-xs font-medium uppercase tracking-wider mb-2">
        <span>{title}</span>
        {icon && <div className="text-slate-400">{icon}</div>}
      </div>
      <div className="flex items-baseline justify-between">
        <div className="text-2xl font-bold font-mono text-slate-100">{value}</div>
        {badge && (
          <span className="px-2 py-0.5 text-xs font-medium rounded-md bg-slate-800 text-slate-300 border border-slate-700">
            {badge}
          </span>
        )}
      </div>
      {subtitle && <div className="text-xs text-slate-500 mt-2">{subtitle}</div>}
    </div>
  );
};
''')

# 4. frontend/src/components/ui/LoadingSpinner.tsx
with open("frontend/src/components/ui/LoadingSpinner.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";

export const LoadingSpinner: React.FC<{ label?: string }> = ({ label = "Executing pipeline..." }) => (
  <div className="flex flex-col items-center justify-center p-12 space-y-4">
    <div className="w-10 h-10 border-4 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin"></div>
    <p className="text-xs font-mono text-slate-400 tracking-wider uppercase animate-pulse">{label}</p>
  </div>
);
''')

# 5. frontend/src/components/layout/Sidebar.tsx
with open("frontend/src/components/layout/Sidebar.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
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
''')

# 6. frontend/src/components/layout/Header.tsx
with open("frontend/src/components/layout/Header.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
import { ShieldCheck, PlayCircle } from "lucide-react";

interface Props {
  title: string;
  subtitle?: string;
  onRunDemo?: () => void;
  isLoading?: boolean;
}

export const Header: React.FC<Props> = ({ title, subtitle, onRunDemo, isLoading }) => {
  return (
    <header className="h-16 border-b border-slate-800/80 bg-slate-900/60 backdrop-blur-md px-8 flex items-center justify-between sticky top-0 z-10">
      <div>
        <h2 className="text-base font-bold text-slate-100 tracking-tight">{title}</h2>
        {subtitle && <p className="text-xs text-slate-400">{subtitle}</p>}
      </div>

      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-emerald-900/60 bg-emerald-950/40 text-emerald-400 text-xs font-mono">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Isotonic Calibrated</span>
        </div>

        {onRunDemo && (
          <button
            onClick={onRunDemo}
            disabled={isLoading}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold transition-all shadow-md shadow-indigo-950"
          >
            <PlayCircle className="w-4 h-4" />
            {isLoading ? "Running Pipeline..." : "Run Demo Pipeline"}
          </button>
        )}
      </div>
    </header>
  );
};
''')

# 7. frontend/src/components/charts/RiskDistributionChart.tsx
with open("frontend/src/components/charts/RiskDistributionChart.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from "recharts";

interface Props {
  data: Array<{ name: string; value: number; color: string }>;
}

export const RiskDistributionChart: React.FC<Props> = ({ data }) => {
  return (
    <div className="w-full h-64">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={80}
            paddingAngle={4}
            dataKey="value"
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} stroke="#070b14" strokeWidth={2} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{ backgroundColor: "#0b1220", borderColor: "#223554", borderRadius: "8px" }}
            itemStyle={{ color: "#f1f5f9", fontSize: "12px", fontFamily: "JetBrains Mono" }}
          />
          <Legend wrapperStyle={{ fontSize: "12px", paddingTop: "10px" }} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
};
''')

# 8. frontend/src/components/charts/CalibrationCurve.tsx
with open("frontend/src/components/charts/CalibrationCurve.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";

interface Props {
  data: Array<{ bin: number; predicted_pd: number; empirical_default_rate: number }>;
}

export const CalibrationCurve: React.FC<Props> = ({ data }) => {
  const chartData = data.map((d) => ({
    ...d,
    perfect_calibration: d.predicted_pd
  }));

  return (
    <div className="w-full h-72">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#16233b" />
          <XAxis dataKey="predicted_pd" stroke="#64748b" fontSize={11} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
          <YAxis stroke="#64748b" fontSize={11} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
          <Tooltip
            contentStyle={{ backgroundColor: "#0b1220", borderColor: "#223554", borderRadius: "8px" }}
            itemStyle={{ fontSize: "12px", fontFamily: "JetBrains Mono" }}
          />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Line
            type="monotone"
            dataKey="empirical_default_rate"
            name="Calibrated Isotonic Model"
            stroke="#10b981"
            strokeWidth={3}
            dot={{ r: 4, fill: "#10b981" }}
          />
          <Line
            type="monotone"
            dataKey="perfect_calibration"
            name="Ideal Reliability (Diagonal)"
            stroke="#64748b"
            strokeDasharray="4 4"
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};
''')

# 9. frontend/src/components/charts/ShapWaterfall.tsx
with open("frontend/src/components/charts/ShapWaterfall.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";

interface Props {
  data: Array<{ feature: string; shap_value: number; abs_shap: number; impact: string }>;
}

export const ShapWaterfall: React.FC<Props> = ({ data }) => {
  return (
    <div className="w-full h-72">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 80, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#16233b" />
          <XAxis type="number" stroke="#64748b" fontSize={11} />
          <YAxis type="category" dataKey="feature" stroke="#94a3b8" fontSize={11} width={100} />
          <Tooltip
            contentStyle={{ backgroundColor: "#0b1220", borderColor: "#223554", borderRadius: "8px" }}
            itemStyle={{ fontSize: "12px", fontFamily: "JetBrains Mono" }}
          />
          <Bar dataKey="shap_value" name="SHAP Attribution (Log-Odds Impact)">
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.shap_value > 0 ? "#f97316" : "#10b981"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};
''')

print("Frontend layout, UI components, and chart wrappers generated successfully")

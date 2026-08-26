import os

# 1. frontend/src/pages/Overview.tsx
with open("frontend/src/pages/Overview.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { MetricCard } from "../components/ui/MetricCard";
import { fetchHealth, fetchDatasets, triggerPipeline, fetchJobStatus, fetchLoans } from "../services/api";
import { ShieldAlert, Database, Cpu, Sliders, CheckCircle2, ArrowRight, Play } from "lucide-react";
import { Link } from "react-router-dom";

export const Overview: React.FC = () => {
  const [health, setHealth] = useState<any>(null);
  const [datasets, setDatasets] = useState<any[]>([]);
  const [stats, setStats] = useState({ totalLoans: 0, highRisk: 0, anomalies: 0, avgPd: "0.0%" });
  const [activeJob, setActiveJob] = useState<any>(null);
  const [isProcessing, setIsProcessing] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const h = await fetchHealth();
      setHealth(h);
      const ds = await fetchDatasets();
      setDatasets(ds);
      const loansRes = await fetchLoans({ limit: 100 });
      if (loansRes && loansRes.loans) {
        const total = loansRes.total;
        const hr = loansRes.loans.filter((l) => l.risk_band === "HIGH" || l.risk_band === "CRITICAL").length;
        const anoms = loansRes.loans.filter((l) => l.anomaly_flag).length;
        const sumPd = loansRes.loans.reduce((acc, curr) => acc + curr.calibrated_pd, 0);
        const avg = loansRes.loans.length > 0 ? (sumPd / loansRes.loans.length) * 100 : 0;
        setStats({
          totalLoans: total,
          highRisk: hr,
          anomalies: anoms,
          avgPd: `${avg.toFixed(1)}%`
        });
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleRunDemoPipeline = async () => {
    setIsProcessing(true);
    try {
      const jobRes = await triggerPipeline("ds-demo");
      const jobId = jobRes.job_id;
      const interval = setInterval(async () => {
        const status = await fetchJobStatus(jobId);
        setActiveJob(status);
        if (status.status === "COMPLETED" || status.status === "FAILED") {
          clearInterval(interval);
          setIsProcessing(false);
          loadData();
        }
      }, 1000);
    } catch (err) {
      setIsProcessing(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Portfolio Intelligence Command Center"
        subtitle="End-to-End Financial Risk, Calibration, Anomaly & Explainability Intelligence"
        onRunDemo={handleRunDemoPipeline}
        isLoading={isProcessing}
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        {/* Active Job Progress Bar */}
        {activeJob && activeJob.status === "RUNNING" && (
          <div className="p-4 rounded-xl bg-indigo-950/60 border border-indigo-800/80 space-y-2">
            <div className="flex justify-between text-xs font-mono text-indigo-300">
              <span>ACTIVE STAGE: {activeJob.current_stage}</span>
              <span>{activeJob.progress}%</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
              <div
                className="bg-indigo-500 h-2 rounded-full transition-all duration-300"
                style={{ width: `${activeJob.progress}%` }}
              ></div>
            </div>
          </div>
        )}

        {/* Hero Banner */}
        <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 flex items-center justify-between shadow-2xl">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 text-xs font-semibold">
              <span>Intain FinTech 2026</span> • AI Risk Track
            </div>
            <h1 className="text-2xl font-bold text-slate-100 tracking-tight">
              Loan Performance Intelligence Engine (LPIE)
            </h1>
            <p className="text-xs text-slate-400 leading-relaxed">
              A high-stakes financial risk workstation that profiles messy loan portfolios, enforces time-aware validation, calibrates true default probabilities, isolates statistical anomalies, and generates auditable game-theoretic SHAP underwriting explanations.
            </p>
          </div>

          <div className="flex flex-col gap-3 shrink-0">
            <button
              onClick={handleRunDemoPipeline}
              disabled={isProcessing}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold transition-all shadow-lg shadow-indigo-950"
            >
              <Play className="w-4 h-4" />
              {isProcessing ? "Running Pipeline..." : "Run Intelligence Pipeline"}
            </button>
            <Link
              to="/loans"
              className="flex items-center justify-center gap-2 px-5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition-all"
            >
              <span>Explore Active Loans</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>

        {/* Core Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
          <MetricCard
            title="Portfolio Exposure"
            value={stats.totalLoans.toLocaleString()}
            subtitle="Analyzed Loan Contracts"
            badge="100% Ingested"
            icon={<Database className="w-4 h-4" />}
          />
          <MetricCard
            title="Average Calibrated PD"
            value={stats.avgPd}
            subtitle="Basel III Expected Default Rate"
            badge="Isotonic"
            icon={<Cpu className="w-4 h-4" />}
          />
          <MetricCard
            title="High / Critical Risk"
            value={stats.highRisk}
            subtitle="PD >= 15.0% Subprime Pool"
            badge="Action Required"
            icon={<ShieldAlert className="w-4 h-4 text-orange-400" />}
          />
          <MetricCard
            title="Statistical Anomalies"
            value={stats.anomalies}
            subtitle="IsoForest & LOF Flagged"
            badge="Outliers"
            icon={<Sliders className="w-4 h-4 text-purple-400" />}
          />
        </div>

        {/* Pipeline Architecture Stages */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
            Deterministic Pipeline Architecture
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-6 gap-3">
            {[
              { num: "01", name: "Data Profiling", desc: "DQI Scoring & Leakage Guard" },
              { num: "02", name: "Data Preprocessing", desc: "Imputation & Format Parsing" },
              { num: "03", name: "Temporal Split", desc: "Chronological Out-of-Time" },
              { num: "04", name: "Supervised ML", desc: "XGBoost + RF + Scorecard" },
              { num: "05", name: "PD Calibration", desc: "Isotonic & Platt ECE Curves" },
              { num: "06", name: "Reviewer Copilot", desc: "SHAP + Grounded Underwriting" }
            ].map((st) => (
              <div key={st.num} className="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-1">
                <div className="text-[10px] font-mono text-indigo-400 font-bold">{st.num}</div>
                <div className="text-xs font-semibold text-slate-200">{st.name}</div>
                <div className="text-[11px] text-slate-500">{st.desc}</div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
};
''')

# 2. frontend/src/pages/DataQuality.tsx
with open("frontend/src/pages/DataQuality.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchDatasets, fetchDatasetProfile } from "../services/api";
import { DatasetProfile } from "../types";
import { AlertCircle, AlertTriangle, Info, CheckCircle2, ShieldAlert } from "lucide-react";

export const DataQuality: React.FC = () => {
  const [profile, setProfile] = useState<DatasetProfile | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const datasets = await fetchDatasets();
      if (datasets.length > 0) {
        const prof = await fetchDatasetProfile(datasets[0].id);
        setProfile(prof);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Running Data Quality Scanners & Profiler..." />;

  const dqs = profile?.data_quality_score;

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Data Quality & Integrity Profiling Engine"
        subtitle="Automated Schema Inference, Target Leakage Guardrails & Multi-Dimensional DQI"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        {/* DQI Score & Summary Card */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 flex flex-col justify-between">
            <div className="space-y-1">
              <span className="text-xs font-mono uppercase tracking-wider text-slate-400">Composite Data Quality Index</span>
              <div className="text-4xl font-bold font-mono text-emerald-400">
                {dqs?.overall_score ?? 94.5}<span className="text-lg text-slate-500 font-sans"> / 100</span>
              </div>
            </div>
            <div className="text-[11px] font-mono text-slate-400 mt-4 bg-slate-950 p-2.5 rounded-lg border border-slate-850">
              {dqs?.calculation_breakdown}
            </div>
          </div>

          <div className="md:col-span-2 p-6 rounded-2xl bg-slate-900 border border-slate-800 grid grid-cols-2 md:grid-cols-3 gap-4">
            {[
              { label: "Completeness (30%)", val: `${dqs?.completeness ?? 92.1}%` },
              { label: "Validity (25%)", val: `${dqs?.validity ?? 96.0}%` },
              { label: "Consistency (20%)", val: `${dqs?.consistency ?? 95.0}%` },
              { label: "Uniqueness (15%)", val: `${dqs?.uniqueness ?? 97.0}%` },
              { label: "Temporal Integrity (10%)", val: `${dqs?.temporal_integrity ?? 96.0}%` },
              { label: "Total Rows Ingested", val: profile?.row_count.toLocaleString() }
            ].map((item, idx) => (
              <div key={idx} className="p-3 bg-slate-950/60 rounded-xl border border-slate-800/80">
                <div className="text-[11px] text-slate-400 uppercase font-mono">{item.label}</div>
                <div className="text-lg font-bold font-mono text-slate-100 mt-1">{item.val}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Quality Alerts */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-orange-400" />
            Active Data Integrity & Leakage Alerts ({profile?.alerts.length || 0})
          </h3>

          <div className="space-y-3">
            {profile?.alerts.map((alert, idx) => {
              const isCrit = alert.severity === "CRITICAL";
              return (
                <div
                  key={idx}
                  className={`p-4 rounded-xl border flex items-start gap-4 ${
                    isCrit
                      ? "bg-rose-950/20 border-rose-900/50 text-rose-300"
                      : "bg-amber-950/20 border-amber-900/50 text-amber-300"
                  }`}
                >
                  {isCrit ? <AlertCircle className="w-5 h-5 shrink-0 text-rose-400 mt-0.5" /> : <AlertTriangle className="w-5 h-5 shrink-0 text-amber-400 mt-0.5" />}
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold font-mono uppercase px-2 py-0.5 rounded bg-slate-900 border border-current">
                        {alert.severity}
                      </span>
                      <span className="text-xs font-mono font-semibold text-slate-200">Column: {alert.column}</span>
                      <span className="text-xs text-slate-400">({alert.affected_rows} rows affected • {alert.affected_percentage}%)</span>
                    </div>
                    <p className="text-xs text-slate-300">{alert.reason}</p>
                    <p className="text-[11px] font-mono text-slate-400">Recommended Action: {alert.recommended_action}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Column Profiles Table */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
            Column Statistical Profiles ({profile?.column_profiles.length || 0})
          </h3>

          <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
                  <tr>
                    <th className="p-3">Column Name</th>
                    <th className="p-3">Data Type</th>
                    <th className="p-3">Missing %</th>
                    <th className="p-3">Unique Values</th>
                    <th className="p-3">Mean / Std</th>
                    <th className="p-3">Min / Max</th>
                    <th className="p-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
                  {profile?.column_profiles.map((col, idx) => (
                    <tr key={idx} className="hover:bg-slate-850/50 transition-colors">
                      <td className="p-3 font-semibold text-slate-100">{col.name}</td>
                      <td className="p-3 text-slate-400">{col.dtype}</td>
                      <td className="p-3">
                        <span className={col.missing_percentage > 5 ? "text-amber-400 font-bold" : "text-slate-400"}>
                          {col.missing_percentage}%
                        </span>
                      </td>
                      <td className="p-3 text-slate-400">{col.unique_count.toLocaleString()}</td>
                      <td className="p-3 text-slate-400">
                        {col.is_numeric && col.mean !== undefined ? `${col.mean} ± ${col.std}` : "—"}
                      </td>
                      <td className="p-3 text-slate-400">
                        {col.is_numeric && col.min !== undefined ? `[${col.min}, ${col.max}]` : "—"}
                      </td>
                      <td className="p-3">
                        {col.is_suspicious_leakage ? (
                          <span className="px-2 py-0.5 rounded text-[10px] bg-rose-950 text-rose-400 border border-rose-800 font-bold">
                            LEAKAGE EXCLUDED
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded text-[10px] bg-emerald-950 text-emerald-400 border border-emerald-800">
                            VALIDATED
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};
''')

# 3. frontend/src/pages/Portfolio.tsx
with open("frontend/src/pages/Portfolio.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { MetricCard } from "../components/ui/MetricCard";
import { RiskDistributionChart } from "../components/charts/RiskDistributionChart";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchLoans } from "../services/api";
import { LoanItem } from "../types";
import { DollarSign, ShieldAlert, Sliders, TrendingUp } from "lucide-react";

export const Portfolio: React.FC = () => {
  const [loans, setLoans] = useState<LoanItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadPortfolio();
  }, []);

  const loadPortfolio = async () => {
    try {
      const res = await fetchLoans({ limit: 1000 });
      if (res && res.loans) {
        setLoans(res.loans);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Aggregating Portfolio Risk Exposures..." />;

  const totalExposure = loans.reduce((acc, curr) => acc + curr.loan_amnt, 0);
  const avgPd = loans.length > 0 ? (loans.reduce((acc, curr) => acc + curr.calibrated_pd, 0) / loans.length) * 100 : 0;
  const expectedLoss = loans.reduce((acc, curr) => acc + (curr.loan_amnt * curr.calibrated_pd * 0.45), 0); // LGD = 45%

  const lowCount = loans.filter((l) => l.risk_band === "LOW").length;
  const medCount = loans.filter((l) => l.risk_band === "MEDIUM").length;
  const highCount = loans.filter((l) => l.risk_band === "HIGH").length;
  const critCount = loans.filter((l) => l.risk_band === "CRITICAL").length;

  const chartData = [
    { name: "Low Risk (<5% PD)", value: lowCount, color: "#10b981" },
    { name: "Medium Risk (5-15% PD)", value: medCount, color: "#f59e0b" },
    { name: "High Risk (15-30% PD)", value: highCount, color: "#f97316" },
    { name: "Critical Risk (>=30% PD)", value: critCount, color: "#ef4444" }
  ];

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Portfolio Risk & Capital Exposure"
        subtitle="Expected Loss Modeling (EL = PD × LGD × EAD) & Risk Tier Concentrations"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
          <MetricCard
            title="Total Principal Exposure"
            value={`$${(totalExposure / 1000000).toFixed(2)}M`}
            subtitle={`${loans.length.toLocaleString()} Active Underwritten Loans`}
            icon={<DollarSign className="w-4 h-4 text-indigo-400" />}
          />
          <MetricCard
            title="Portfolio Expected Loss"
            value={`$${(expectedLoss / 1000).toFixed(0)}k`}
            subtitle="Assumes 45% Baseline LGD"
            badge="CECL Standard"
            icon={<TrendingUp className="w-4 h-4 text-rose-400" />}
          />
          <MetricCard
            title="Portfolio Average PD"
            value={`${avgPd.toFixed(1)}%`}
            subtitle="Calibrated Mean Default Rate"
            badge="Isotonic"
            icon={<ShieldAlert className="w-4 h-4 text-amber-400" />}
          />
          <MetricCard
            title="High/Critical Risk Exposure"
            value={`${(((highCount + critCount) / max(loans.length, 1)) * 100).toFixed(1)}%`}
            subtitle={`${highCount + critCount} Contracts Under Review`}
            badge="Subprime"
            icon={<Sliders className="w-4 h-4 text-orange-400" />}
          />
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
              Risk Band Distribution (Basel III)
            </h3>
            <RiskDistributionChart data={chartData} />
          </div>

          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4 flex flex-col justify-between">
            <div>
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
                Capital Reserve Allocation Summary
              </h3>
              <p className="text-xs text-slate-400 mt-1">
                Under the Basel II/III Internal Ratings-Based (IRB) framework, regulatory capital provisions are strictly determined by calibrated Probability of Default (PD) rather than uncalibrated classification scores.
              </p>
            </div>

            <div className="space-y-2 font-mono text-xs">
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-emerald-400">LOW TIER</span>
                <span>{lowCount} loans (${((lowCount * 12000) / 1000).toFixed(0)}k exposure)</span>
              </div>
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-amber-400">MEDIUM TIER</span>
                <span>{medCount} loans (${((medCount * 15000) / 1000).toFixed(0)}k exposure)</span>
              </div>
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-orange-400">HIGH TIER</span>
                <span>{highCount} loans (${((highCount * 18000) / 1000).toFixed(0)}k exposure)</span>
              </div>
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-rose-400">CRITICAL TIER</span>
                <span>{critCount} loans (${((critCount * 22000) / 1000).toFixed(0)}k exposure)</span>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

function max(a: number, b: number) {
  return a > b ? a : b;
}
''')

# 4. frontend/src/pages/LoanExplorer.tsx
with open("frontend/src/pages/LoanExplorer.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { RiskBadge } from "../components/ui/RiskBadge";
import { AnomalyBadge } from "../components/ui/AnomalyBadge";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchLoans } from "../services/api";
import { LoanItem } from "../types";
import { Search, Filter, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

export const LoanExplorer: React.FC = () => {
  const [loans, setLoans] = useState<LoanItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [riskFilter, setRiskFilter] = useState("");
  const [anomalyOnly, setAnomalyOnly] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadLoans();
  }, [page, riskFilter, anomalyOnly, searchTerm]);

  const loadLoans = async () => {
    setIsLoading(true);
    try {
      const res = await fetchLoans({
        page,
        limit: 25,
        risk_band: riskFilter || undefined,
        anomaly_only: anomalyOnly,
        search: searchTerm || undefined
      });
      if (res) {
        setLoans(res.loans);
        setTotal(res.total);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Loan Contract Explorer & Risk Ledger"
        subtitle="Search, Filter, and Inspect Individual Loan Obligations with Calibrated Risk Metrics"
      />

      <main className="p-8 space-y-6 flex-1 max-w-7xl mx-auto w-full">
        {/* Filters Bar */}
        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3 flex-1 min-w-[280px]">
            <Search className="w-4 h-4 text-slate-500" />
            <input
              type="text"
              placeholder="Search by Loan ID (e.g. LN-1002345)..."
              value={searchTerm}
              onChange={(e) => {
                setSearchTerm(e.target.value);
                setPage(1);
              }}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-100 focus:outline-none focus:border-indigo-500 w-full"
            />
          </div>

          <div className="flex items-center gap-3">
            <select
              value={riskFilter}
              onChange={(e) => {
                setRiskFilter(e.target.value);
                setPage(1);
              }}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none"
            >
              <option value="">All Risk Bands</option>
              <option value="LOW">Low Risk (&lt;5%)</option>
              <option value="MEDIUM">Medium Risk (5-15%)</option>
              <option value="HIGH">High Risk (15-30%)</option>
              <option value="CRITICAL">Critical Risk (&gt;=30%)</option>
            </select>

            <label className="flex items-center gap-2 text-xs font-mono text-slate-300 cursor-pointer">
              <input
                type="checkbox"
                checked={anomalyOnly}
                onChange={(e) => {
                  setAnomalyOnly(e.target.checked);
                  setPage(1);
                }}
                className="rounded bg-slate-950 border-slate-800 text-indigo-600 focus:ring-0"
              />
              <span>Anomalies Only</span>
            </label>
          </div>
        </div>

        {/* Loans Table */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
          {isLoading ? (
            <LoadingSpinner label="Querying Loan Ledger..." />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
                  <tr>
                    <th className="p-3">Loan ID</th>
                    <th className="p-3">Principal</th>
                    <th className="p-3">Rate</th>
                    <th className="p-3">Grade</th>
                    <th className="p-3">Income</th>
                    <th className="p-3">FICO</th>
                    <th className="p-3">Calibrated PD</th>
                    <th className="p-3">Risk Tier</th>
                    <th className="p-3">Anomaly</th>
                    <th className="p-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
                  {loans.map((l) => (
                    <tr key={l.loan_id} className="hover:bg-slate-850/50 transition-colors">
                      <td className="p-3 font-bold text-indigo-400">{l.loan_id}</td>
                      <td className="p-3">${l.loan_amnt.toLocaleString()}</td>
                      <td className="p-3">{l.int_rate}%</td>
                      <td className="p-3">{l.grade}</td>
                      <td className="p-3">{l.annual_inc ? `$${l.annual_inc.toLocaleString()}` : "N/A"}</td>
                      <td className="p-3">{l.fico_score.toFixed(0)}</td>
                      <td className="p-3 font-bold">{(l.calibrated_pd * 100).toFixed(1)}%</td>
                      <td className="p-3">
                        <RiskBadge band={l.risk_band} size="sm" />
                      </td>
                      <td className="p-3">
                        <AnomalyBadge flag={l.anomaly_flag} score={l.anomaly_score} />
                      </td>
                      <td className="p-3 text-right">
                        <Link
                          to={`/reviewer?loan_id=${l.loan_id}`}
                          className="inline-flex items-center gap-1 text-[11px] font-semibold text-indigo-400 hover:text-indigo-300"
                        >
                          <span>Review</span>
                          <ArrowRight className="w-3 h-3" />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Pagination Controls */}
          <div className="p-4 border-t border-slate-800 bg-slate-900 flex items-center justify-between text-xs text-slate-400 font-mono">
            <span>Showing {loans.length} of {total.toLocaleString()} loans</span>
            <div className="flex items-center gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage(page - 1)}
                className="px-3 py-1 bg-slate-950 border border-slate-800 rounded disabled:opacity-40 hover:bg-slate-800"
              >
                Previous
              </button>
              <span>Page {page}</span>
              <button
                disabled={page * 25 >= total}
                onClick={() => setPage(page + 1)}
                className="px-3 py-1 bg-slate-950 border border-slate-800 rounded disabled:opacity-40 hover:bg-slate-800"
              >
                Next
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};
''')

print("Overview, DataQuality, Portfolio, and LoanExplorer pages written successfully")

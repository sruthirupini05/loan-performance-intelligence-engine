import React, { useEffect, useState } from "react";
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

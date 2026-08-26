import os

# 8. frontend/src/pages/ModelPerformance.tsx
with open("frontend/src/pages/ModelPerformance.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchModels } from "../services/api";
import { CheckCircle2 } from "lucide-react";

export const ModelPerformance: React.FC = () => {
  const [modelsData, setModelsData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const res = await fetchModels();
      setModelsData(res);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Retrieving Model Registry Metrics & Benchmark Lineage..." />;

  const split = modelsData?.temporal_split || {};
  const models = modelsData?.models || [];

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Model Registry & Supervised Benchmark Arena"
        subtitle="Rigorous Comparison: Logistic Regression Scorecard vs Random Forest vs XGBoost"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-3">
          <div className="text-xs font-mono uppercase text-indigo-400 font-bold">Validation Strategy</div>
          <h3 className="text-base font-bold text-slate-100">
            Strict Time-Aware Out-of-Time Cohort Partitioning
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 font-mono text-xs mt-3">
            <div className="p-3 bg-slate-950 rounded-xl border border-slate-800">
              <span className="text-slate-400">Training Cohort (70%):</span>
              <div className="font-bold text-slate-200 mt-1">{split.train_period ?? "2018-01 to 2021-12"}</div>
              <div className="text-[10px] text-slate-500 mt-0.5">{split.train_rows?.toLocaleString() ?? 700} loans</div>
            </div>
            <div className="p-3 bg-slate-950 rounded-xl border border-slate-800">
              <span className="text-slate-400">Validation Cohort (15%):</span>
              <div className="font-bold text-slate-200 mt-1">{split.val_period ?? "2022-01 to 2022-12"}</div>
              <div className="text-[10px] text-slate-500 mt-0.5">{split.val_rows?.toLocaleString() ?? 150} loans (Calibration)</div>
            </div>
            <div className="p-3 bg-slate-950 rounded-xl border border-slate-800">
              <span className="text-slate-400">Test Holdout Cohort (15%):</span>
              <div className="font-bold text-slate-200 mt-1">{split.test_period ?? "2023-01 to 2023-12"}</div>
              <div className="text-[10px] text-slate-500 mt-0.5">{split.test_rows?.toLocaleString() ?? 150} loans (Out-of-Time)</div>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
            Model Evaluation Metrics (Out-of-Time Test Set)
          </h3>

          <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
                <tr>
                  <th className="p-3">Model Architecture</th>
                  <th className="p-3">ROC-AUC</th>
                  <th className="p-3">PR-AUC</th>
                  <th className="p-3">Precision</th>
                  <th className="p-3">Recall</th>
                  <th className="p-3">F1-Score</th>
                  <th className="p-3">Calibrated Brier</th>
                  <th className="p-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
                {models.map((m: any, idx: number) => {
                  const met = m.metrics;
                  const isPrimary = m.model_name === "XGBoost";
                  return (
                    <tr key={idx} className={isPrimary ? "bg-indigo-950/20" : "hover:bg-slate-850/50"}>
                      <td className="p-3 font-bold text-slate-100 flex items-center gap-2">
                        {isPrimary && <CheckCircle2 className="w-3.5 h-3.5 text-indigo-400" />}
                        {m.model_name}
                      </td>
                      <td className="p-3 font-bold text-emerald-400">{met.roc_auc}</td>
                      <td className="p-3 text-indigo-300">{met.pr_auc}</td>
                      <td className="p-3">{met.precision}</td>
                      <td className="p-3">{met.recall}</td>
                      <td className="p-3">{met.f1_score}</td>
                      <td className="p-3 text-emerald-400">{met.brier_score_calibrated}</td>
                      <td className="p-3">
                        {isPrimary ? (
                          <span className="px-2 py-0.5 rounded text-[10px] bg-indigo-950 text-indigo-300 border border-indigo-800 font-bold">
                            PRIMARY CHAMPION
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded text-[10px] bg-slate-800 text-slate-400">
                            BENCHMARK
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  );
};
''')

# 9. frontend/src/pages/ModelMonitoring.tsx
with open("frontend/src/pages/ModelMonitoring.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchDriftReport } from "../services/api";

export const ModelMonitoring: React.FC = () => {
  const [report, setReport] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const res = await fetchDriftReport();
      setReport(res);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Scanning Population Stability Index (PSI) Drift..." />;

  const alerts = report?.alerts || [];

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Model & Population Drift Monitoring"
        subtitle="Population Stability Index (PSI), Concept Drift Alarms & Feature Distribution Shifts"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-3">
          <div className="text-xs font-mono uppercase text-indigo-400 font-bold">Drift Standards</div>
          <h3 className="text-base font-bold text-slate-100">
            Population Stability Index (PSI) Governance
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 font-mono text-xs mt-2">
            <div className="p-3 bg-emerald-950/30 border border-emerald-800/50 rounded-xl text-emerald-300">
              <span className="font-bold">PSI &lt; 0.10</span>: Population Stable (No Action)
            </div>
            <div className="p-3 bg-amber-950/30 border border-amber-800/50 rounded-xl text-amber-300">
              <span className="font-bold">0.10 &lt;= PSI &lt;= 0.25</span>: Moderate Shift (Monitor)
            </div>
            <div className="p-3 bg-rose-950/30 border border-rose-800/50 rounded-xl text-rose-300">
              <span className="font-bold">PSI &gt; 0.25</span>: Significant Drift (Retrain Model)
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
            Feature Population Stability Table
          </h3>

          <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
                <tr>
                  <th className="p-3">Feature Name</th>
                  <th className="p-3">PSI Value</th>
                  <th className="p-3">Baseline Mean</th>
                  <th className="p-3">Current Mean</th>
                  <th className="p-3">Severity</th>
                  <th className="p-3">Diagnostics</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
                {alerts.map((a: any, idx: number) => (
                  <tr key={idx} className="hover:bg-slate-850/50">
                    <td className="p-3 font-bold text-slate-100">{a.feature}</td>
                    <td className="p-3 font-bold text-indigo-400">{a.psi_value}</td>
                    <td className="p-3 text-slate-400">{a.baseline_mean}</td>
                    <td className="p-3 text-slate-400">{a.current_mean}</td>
                    <td className="p-3">
                      <span className="px-2 py-0.5 rounded text-[10px] bg-emerald-950 text-emerald-400 border border-emerald-800">
                        {a.severity}
                      </span>
                    </td>
                    <td className="p-3 text-slate-400">{a.message}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  );
};
''')

# 10. frontend/src/pages/ReviewerCopilot.tsx
with open("frontend/src/pages/ReviewerCopilot.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Header } from "../components/layout/Header";
import { RiskBadge } from "../components/ui/RiskBadge";
import { AnomalyBadge } from "../components/ui/AnomalyBadge";
import { ShapWaterfall } from "../components/charts/ShapWaterfall";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchLoanDetail, fetchReviewerExplanation, sendReviewerChat } from "../services/api";
import { LoanDetail, ReviewerResponse } from "../types";
import { Bot, Send, ShieldCheck, FileCheck2 } from "lucide-react";

export const ReviewerCopilot: React.FC = () => {
  const [searchParams] = useSearchParams();
  const loanId = searchParams.get("loan_id") || "LN-10001";

  const [loan, setLoan] = useState<LoanDetail | null>(null);
  const [review, setReview] = useState<ReviewerResponse | null>(null);
  const [chatMessages, setChatMessages] = useState<Array<{ role: string; text: string }>>([]);
  const [inputMsg, setInputMsg] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSending, setIsSending] = useState(false);

  useEffect(() => {
    loadData();
  }, [loanId]);

  const loadData = async () => {
    setIsLoading(true);
    try {
      const l = await fetchLoanDetail(loanId);
      setLoan(l);
      const r = await fetchReviewerExplanation(loanId);
      setReview(r);
      setChatMessages([
        {
          role: "assistant",
          text: `Hello Underwriter. I have analyzed loan ${loanId} using our calibrated XGBoost model and SHAP explainability core. Calibrated PD is ${(l.prediction.calibrated_pd * 100).toFixed(1)}% (${l.prediction.risk_band} risk). What questions do you have?`
        }
      ]);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendChat = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMsg.trim()) return;

    const userText = inputMsg;
    setInputMsg("");
    setChatMessages((prev) => [...prev, { role: "user", text: userText }]);
    setIsSending(true);

    try {
      const resp = await sendReviewerChat(loanId, userText);
      setChatMessages((prev) => [...prev, { role: "assistant", text: resp.response }]);
    } catch (err) {
      setChatMessages((prev) => [...prev, { role: "assistant", text: "Error reaching Reviewer Copilot layer." }]);
    } finally {
      setIsSending(false);
    }
  };

  if (isLoading) return <LoadingSpinner label={`Generating Grounded Underwriting Brief for ${loanId}...`} />;

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title={`Underwriter Reviewer Copilot — ${loanId}`}
        subtitle="Auditable Risk Brief Grounded in Deterministic Model Outputs & SHAP Game Theory"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 grid grid-cols-1 md:grid-cols-4 gap-6 items-center">
          <div className="space-y-1">
            <span className="text-xs font-mono uppercase text-slate-400">Calibrated Default Risk</span>
            <div className="text-3xl font-bold font-mono text-slate-100">
              {((loan?.prediction.calibrated_pd ?? 0) * 100).toFixed(1)}%
            </div>
            <div className="mt-1"><RiskBadge band={loan?.prediction.risk_band || "LOW"} /></div>
          </div>

          <div className="space-y-1 font-mono text-xs text-slate-300">
            <div><span className="text-slate-500">Principal: </span>${loan?.raw_attributes.loan_amnt?.toLocaleString()}</div>
            <div><span className="text-slate-500">Income: </span>${loan?.raw_attributes.annual_inc?.toLocaleString() ?? "N/A"}</div>
            <div><span className="text-slate-500">Rate: </span>{loan?.raw_attributes.int_rate}%</div>
          </div>

          <div className="space-y-1 font-mono text-xs text-slate-300">
            <div><span className="text-slate-500">FICO: </span>{loan?.raw_attributes.fico_score ?? loan?.raw_attributes.fico_range_low}</div>
            <div><span className="text-slate-500">DTI: </span>{loan?.raw_attributes.dti}%</div>
            <div><span className="text-slate-500">Grade / Term: </span>{loan?.raw_attributes.grade} ({loan?.raw_attributes.term})</div>
          </div>

          <div className="space-y-2">
            <span className="text-xs font-mono uppercase text-slate-400">Anomaly Scan</span>
            <div><AnomalyBadge flag={loan?.anomaly.anomaly_flag || false} score={loan?.anomaly.anomaly_score} /></div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200 font-mono">
              SHAP Game-Theoretic Attribution
            </h3>
            <ShapWaterfall data={loan?.explanation.top_waterfall_contributions || []} />
          </div>

          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4 flex flex-col justify-between">
            <div className="space-y-3 font-sans">
              <div className="flex items-center gap-2 text-xs font-mono text-indigo-400 font-bold uppercase">
                <FileCheck2 className="w-4 h-4" />
                Underwriter Executive Brief
              </div>
              <p className="text-xs text-slate-300 leading-relaxed bg-slate-950 p-3.5 rounded-xl border border-slate-800">
                {review?.executive_summary}
              </p>

              <div className="space-y-1.5 font-mono text-xs">
                <span className="text-slate-400 font-bold uppercase">Recommended Verification Questions:</span>
                <ul className="list-disc list-inside text-slate-300 space-y-1 text-[11px]">
                  {review?.reviewer_underwriting_questions.map((q, idx) => (
                    <li key={idx}>{q}</li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="text-[11px] font-mono text-slate-500 flex items-center gap-2 pt-2 border-t border-slate-800">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>Grounded in {review?.llm_model}</span>
            </div>
          </div>
        </div>

        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-indigo-400 font-bold uppercase">
            <Bot className="w-4 h-4" />
            Reviewer Copilot Q&A
          </div>

          <div className="space-y-3 max-h-64 overflow-y-auto p-4 bg-slate-950 rounded-xl border border-slate-800 font-sans text-xs">
            {chatMessages.map((m, idx) => (
              <div key={idx} className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`p-3 rounded-xl max-w-xl ${
                    m.role === "user"
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-900 text-slate-200 border border-slate-800 font-mono"
                  }`}
                >
                  {m.text}
                </div>
              </div>
            ))}
          </div>

          <form onSubmit={handleSendChat} className="flex gap-2">
            <input
              type="text"
              placeholder="Ask Copilot (e.g., 'Why is this classified high risk?' or 'What happens if income drops?')..."
              value={inputMsg}
              onChange={(e) => setInputMsg(e.target.value)}
              className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-4 py-2 text-xs text-slate-100 focus:outline-none focus:border-indigo-500"
            />
            <button
              type="submit"
              disabled={isSending}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-white text-xs font-bold font-mono disabled:opacity-50 flex items-center gap-2"
            >
              <Send className="w-3.5 h-3.5" />
              Send
            </button>
          </form>
        </div>
      </main>
    </div>
  );
};
''')

# 11. frontend/src/pages/AuditTrail.tsx
with open("frontend/src/pages/AuditTrail.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchAuditTrail } from "../services/api";

export const AuditTrail: React.FC = () => {
  const [records, setRecords] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadAudit();
  }, []);

  const loadAudit = async () => {
    try {
      const res = await fetchAuditTrail();
      setRecords(res);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Retrieving Cryptographic Audit & Lineage Logs..." />;

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Regulatory Audit Trail & Decision Lineage"
        subtitle="Immutable SHA-256 Input Hashes, Versioned Model Checkpoints & Reproducibility Logs"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
              <tr>
                <th className="p-3">Prediction ID</th>
                <th className="p-3">Loan ID</th>
                <th className="p-3">Model Version</th>
                <th className="p-3">Feature Pipeline</th>
                <th className="p-3">Calibrated PD</th>
                <th className="p-3">Risk Band</th>
                <th className="p-3">Audit Hash</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
              {records.map((r, idx) => (
                <tr key={idx} className="hover:bg-slate-850/50">
                  <td className="p-3 text-indigo-400 font-semibold">{r.prediction_id}</td>
                  <td className="p-3 font-bold text-slate-100">{r.loan_id}</td>
                  <td className="p-3 text-slate-400">{r.model_version}</td>
                  <td className="p-3 text-slate-400">{r.feature_version}</td>
                  <td className="p-3 font-bold">{(r.calibrated_pd * 100).toFixed(1)}%</td>
                  <td className="p-3">{r.risk_band}</td>
                  <td className="p-3 text-slate-500 font-mono">{r.audit_hash}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </main>
    </div>
  );
};
''')

# 12. frontend/src/pages/SystemHealth.tsx
with open("frontend/src/pages/SystemHealth.tsx", "w", encoding="utf-8") as f:
    f.write('''import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchHealth } from "../services/api";
import { CheckCircle2 } from "lucide-react";

export const SystemHealth: React.FC = () => {
  const [health, setHealth] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadHealth();
  }, []);

  const loadHealth = async () => {
    try {
      const res = await fetchHealth();
      setHealth(res);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Querying Engine Health Probes..." />;

  const comps = health?.components || {};

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="System Health & Operational Status"
        subtitle="Microservice Readiness Probes, Component Connectivity & Subsystem Telemetry"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full font-mono">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200">
              Subsystem Readiness Matrix
            </h3>

            <div className="space-y-3 text-xs">
              {Object.entries(comps).map(([k, v]) => (
                <div key={k} className="flex justify-between items-center p-3 bg-slate-950 rounded-xl border border-slate-800">
                  <span className="text-slate-400 capitalize">{k.replace("_", " ")}</span>
                  <span className="text-emerald-400 font-bold flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    {String(v)}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4 flex flex-col justify-between">
            <div className="space-y-2">
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200">
                Application Telemetry
              </h3>
              <div className="text-xs text-slate-400 space-y-1">
                <div>App Version: <span className="text-slate-100 font-bold">{health?.version}</span></div>
                <div>Runtime Mode: <span className="text-emerald-400 font-bold">Deterministic Production</span></div>
                <div>Timestamp: <span className="text-slate-300">{health?.timestamp}</span></div>
              </div>
            </div>

            <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-[11px] text-slate-500">
              API Documentation available at: <code className="text-indigo-400">/docs</code>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};
''')

# 13. frontend/src/App.tsx
with open("frontend/src/App.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { Sidebar } from "./components/layout/Sidebar";
import { Overview } from "./pages/Overview";
import { DataQuality } from "./pages/DataQuality";
import { Portfolio } from "./pages/Portfolio";
import { LoanExplorer } from "./pages/LoanExplorer";
import { RiskAnalysis } from "./pages/RiskAnalysis";
import { AnomalyCenter } from "./pages/AnomalyCenter";
import { ScenarioLab } from "./pages/ScenarioLab";
import { ModelPerformance } from "./pages/ModelPerformance";
import { ModelMonitoring } from "./pages/ModelMonitoring";
import { ReviewerCopilot } from "./pages/ReviewerCopilot";
import { AuditTrail } from "./pages/AuditTrail";
import { SystemHealth } from "./pages/SystemHealth";

export const App: React.FC = () => {
  return (
    <Router>
      <div className="flex min-h-screen bg-slate-950 text-slate-100 font-sans">
        <Sidebar />
        <div className="flex-1 flex flex-col overflow-x-hidden">
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/data-quality" element={<DataQuality />} />
            <Route path="/portfolio" element={<Portfolio />} />
            <Route path="/loans" element={<LoanExplorer />} />
            <Route path="/risk-analysis" element={<RiskAnalysis />} />
            <Route path="/anomaly" element={<AnomalyCenter />} />
            <Route path="/scenarios" element={<ScenarioLab />} />
            <Route path="/models" element={<ModelPerformance />} />
            <Route path="/monitoring" element={<ModelMonitoring />} />
            <Route path="/reviewer" element={<ReviewerCopilot />} />
            <Route path="/audit" element={<AuditTrail />} />
            <Route path="/health" element={<SystemHealth />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
};

export default App;
''')

# 14. frontend/src/main.tsx
with open("frontend/src/main.tsx", "w", encoding="utf-8") as f:
    f.write('''import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
''')

print("All remaining frontend pages and App entry points generated successfully")

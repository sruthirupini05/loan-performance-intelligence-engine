import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchLoans } from "../services/api";
import { LoanItem } from "../types";
import { AlertTriangle, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

export const AnomalyCenter: React.FC = () => {
  const [loans, setLoans] = useState<LoanItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const res = await fetchLoans({ limit: 500 });
      if (res && res.loans) setLoans(res.loans);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Running Isolation Forest & LOF Outlier Scanners..." />;

  const q1 = loans.filter((l) => (l.risk_band === "HIGH" || l.risk_band === "CRITICAL") && l.anomaly_flag);
  const q2 = loans.filter((l) => (l.risk_band === "HIGH" || l.risk_band === "CRITICAL") && !l.anomaly_flag);
  const q3 = loans.filter((l) => (l.risk_band === "LOW" || l.risk_band === "MEDIUM") && l.anomaly_flag);
  const q4 = loans.filter((l) => (l.risk_band === "LOW" || l.risk_band === "MEDIUM") && !l.anomaly_flag);

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Multivariate Anomaly & Outlier Intelligence Center"
        subtitle="Ensemble Isolation Forest + Local Outlier Factor (LOF) Decoupled from Credit Risk"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-2">
          <div className="text-xs font-mono uppercase text-indigo-400 font-bold">Domain Differentiator</div>
          <h3 className="text-base font-bold text-slate-100">
            Why High Risk Is Statistically Distinct From Anomaly
          </h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            A borrower with low FICO, high DTI, and prior delinquencies is <span className="text-amber-400 font-semibold">high risk but normal</span>. Conversely, an applicant stating $750k salary borrowing $5,000 at a 32% interest rate is <span className="text-purple-400 font-semibold">statistically anomalous</span> (structuring error or identity spoofing).
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-5 rounded-xl bg-slate-900 border border-rose-900/40 space-y-3">
            <span className="text-xs font-mono font-bold text-rose-400 uppercase">Q1: High Risk + Anomalous ({q1.length})</span>
            <p className="text-[11px] text-slate-400">Severe credit default risk combined with irregular multivariate loan attributes.</p>
          </div>

          <div className="p-5 rounded-xl bg-slate-900 border border-orange-900/40 space-y-3">
            <span className="text-xs font-mono font-bold text-orange-400 uppercase">Q2: High Risk + Normal ({q2.length})</span>
            <p className="text-[11px] text-slate-400">Standard subprime profile conforming to historical default distributions.</p>
          </div>

          <div className="p-5 rounded-xl bg-slate-900 border border-purple-900/40 space-y-3">
            <span className="text-xs font-mono font-bold text-purple-400 uppercase">Q3: Low Risk + Anomalous ({q3.length})</span>
            <p className="text-[11px] text-slate-400">Prime borrower with unusual contract structuring or outlier attributes requiring audit.</p>
          </div>

          <div className="p-5 rounded-xl bg-slate-900 border border-emerald-900/40 space-y-3">
            <span className="text-xs font-mono font-bold text-emerald-400 uppercase">Q4: Low Risk + Normal ({q4.length})</span>
            <p className="text-[11px] text-slate-400">High credit quality borrower conforming to normal distribution patterns.</p>
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
            Flagged Outlier Loan Obligations ({q1.length + q3.length})
          </h3>

          <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
                <tr>
                  <th className="p-3">Loan ID</th>
                  <th className="p-3">Principal</th>
                  <th className="p-3">Rate</th>
                  <th className="p-3">Income</th>
                  <th className="p-3">FICO</th>
                  <th className="p-3">PD</th>
                  <th className="p-3">Anomaly Score</th>
                  <th className="p-3 text-right">Review</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
                {[...q1, ...q3].slice(0, 15).map((l) => (
                  <tr key={l.loan_id} className="hover:bg-slate-850/50">
                    <td className="p-3 font-bold text-indigo-400">{l.loan_id}</td>
                    <td className="p-3">${l.loan_amnt.toLocaleString()}</td>
                    <td className="p-3">{l.int_rate}%</td>
                    <td className="p-3">{l.annual_inc ? `$${l.annual_inc.toLocaleString()}` : "N/A"}</td>
                    <td className="p-3">{l.fico_score.toFixed(0)}</td>
                    <td className="p-3 font-bold">{(l.calibrated_pd * 100).toFixed(1)}%</td>
                    <td className="p-3 text-purple-400 font-bold">{l.anomaly_score.toFixed(3)}</td>
                    <td className="p-3 text-right">
                      <Link
                        to={`/reviewer?loan_id=${l.loan_id}`}
                        className="inline-flex items-center gap-1 text-[11px] font-semibold text-indigo-400 hover:text-indigo-300"
                      >
                        <span>Inspect</span>
                        <ArrowRight className="w-3 h-3" />
                      </Link>
                    </td>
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

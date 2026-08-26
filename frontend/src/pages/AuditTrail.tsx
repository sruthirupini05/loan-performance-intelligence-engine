import React, { useEffect, useState } from "react";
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

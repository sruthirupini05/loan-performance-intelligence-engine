import React, { useEffect, useState } from "react";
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

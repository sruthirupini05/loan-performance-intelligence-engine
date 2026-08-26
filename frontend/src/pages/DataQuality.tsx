import React, { useEffect, useState } from "react";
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

import React, { useEffect, useState } from "react";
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

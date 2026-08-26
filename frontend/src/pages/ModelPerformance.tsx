import React, { useEffect, useState } from "react";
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

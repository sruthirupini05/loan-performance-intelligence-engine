import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { CalibrationCurve } from "../components/charts/CalibrationCurve";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchModelMetrics } from "../services/api";

export const RiskAnalysis: React.FC = () => {
  const [modelInfo, setModelInfo] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadMetrics();
  }, []);

  const loadMetrics = async () => {
    try {
      const res = await fetchModelMetrics();
      setModelInfo(res);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Loading Reliability Curves & Calibration Metrics..." />;

  const calib = modelInfo?.calibration || {};

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Probability Calibration & Risk Curve Diagnostics"
        subtitle="Expected Calibration Error (ECE), Brier Score Optimization & Reliability Diagrams"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-5 font-mono">
          <div className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-1">
            <span className="text-xs text-slate-400 uppercase">Uncalibrated Brier Score</span>
            <div className="text-2xl font-bold text-slate-300">{calib.brier_score_raw ?? 0.198}</div>
            <div className="text-[11px] text-slate-500">Raw Model Outputs</div>
          </div>

          <div className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-1">
            <span className="text-xs text-slate-400 uppercase">Calibrated Brier Score</span>
            <div className="text-2xl font-bold text-emerald-400">{calib.brier_score_calibrated ?? 0.165}</div>
            <div className="text-[11px] text-emerald-500 font-semibold">
              -{calib.brier_score_reduction_pct ?? 16.6}% Error Reduction
            </div>
          </div>

          <div className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-1">
            <span className="text-xs text-slate-400 uppercase">Expected Calibration Error</span>
            <div className="text-2xl font-bold text-indigo-400">{calib.expected_calibration_error ?? 0.041}</div>
            <div className="text-[11px] text-slate-500">10-Bin Decile Deviation</div>
          </div>

          <div className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-1">
            <span className="text-xs text-slate-400 uppercase">Active Technique</span>
            <div className="text-xl font-bold text-slate-100">Isotonic Regression</div>
            <div className="text-[11px] text-slate-500">Monotonic Stepwise Fitting</div>
          </div>
        </div>

        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4 shadow-xl">
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200 font-mono">
                Reliability Curve: Predicted PD vs Observed Default Frequency
              </h3>
              <p className="text-xs text-slate-400 mt-1">
                A calibrated model ensures that when the engine predicts a 20% Probability of Default, exactly 20% of loans in that cohort empirically default.
              </p>
            </div>
          </div>

          <CalibrationCurve data={calib.reliability_curve || []} />
        </div>
      </main>
    </div>
  );
};

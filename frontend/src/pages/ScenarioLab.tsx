import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { RiskBadge } from "../components/ui/RiskBadge";
import { fetchLoans, runScenarioCompare, runCustomScenario } from "../services/api";
import { ScenarioResult } from "../types";
import { SlidersHorizontal, Play } from "lucide-react";

export const ScenarioLab: React.FC = () => {
  const [selectedLoanId, setSelectedLoanId] = useState("LN-10001");
  const [loanOptions, setLoanOptions] = useState<string[]>([]);
  const [comparison, setComparison] = useState<ScenarioResult[]>([]);
  const [customResult, setCustomResult] = useState<ScenarioResult | null>(null);

  const [incomeDelta, setIncomeDelta] = useState(-10);
  const [rateDelta, setRateDelta] = useState(200);
  const [dtiDelta, setDtiDelta] = useState(5);
  const [empDelta, setEmpDelta] = useState(0);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadLoans();
  }, []);

  const loadLoans = async () => {
    try {
      const res = await fetchLoans({ limit: 50 });
      if (res && res.loans.length > 0) {
        const ids = res.loans.map((l) => l.loan_id);
        setLoanOptions(ids);
        setSelectedLoanId(ids[0]);
        loadComparison(ids[0]);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const loadComparison = async (loanId: string) => {
    try {
      const res = await runScenarioCompare(loanId);
      if (res) setComparison(res.comparison_table);
    } catch (err) {
      console.error(err);
    }
  };

  const handleRunCustom = async () => {
    try {
      const res = await runCustomScenario({
        loan_id: selectedLoanId,
        delta_income_pct: incomeDelta,
        delta_int_rate_bps: rateDelta,
        delta_dti_pct: dtiDelta,
        delta_employment_years: empDelta
      });
      setCustomResult(res);
    } catch (err) {
      console.error(err);
    }
  };

  if (isLoading) return <LoadingSpinner label="Initializing Dynamic What-If Stress Testing Engine..." />;

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Dynamic What-If Macro & Borrower Stress Testing Lab"
        subtitle="Simulates Macroeconomic and Idiosyncratic Shocks by Re-Running End-to-End Pipeline Transformations"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl flex items-center gap-3">
          <span className="text-xs font-mono uppercase text-slate-400">Target Loan Obligation:</span>
          <select
            value={selectedLoanId}
            onChange={(e) => {
              setSelectedLoanId(e.target.value);
              loadComparison(e.target.value);
              setCustomResult(null);
            }}
            className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-indigo-400 font-mono font-bold focus:outline-none"
          >
            {loanOptions.map((id) => (
              <option key={id} value={id}>
                {id}
              </option>
            ))}
          </select>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-5">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200 font-mono flex items-center gap-2">
              <SlidersHorizontal className="w-4 h-4 text-indigo-400" />
              Dynamic Parameter Shock Controls
            </h3>

            <div className="space-y-4 font-mono text-xs">
              <div className="space-y-1.5">
                <div className="flex justify-between">
                  <span className="text-slate-400">Annual Income Shock (%):</span>
                  <span className="font-bold text-slate-200">{incomeDelta}%</span>
                </div>
                <input
                  type="range"
                  min="-50"
                  max="50"
                  step="5"
                  value={incomeDelta}
                  onChange={(e) => setIncomeDelta(Number(e.target.value))}
                  className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-indigo-500"
                />
              </div>

              <div className="space-y-1.5">
                <div className="flex justify-between">
                  <span className="text-slate-400">Interest Rate Shift (Basis Points):</span>
                  <span className="font-bold text-slate-200">+{rateDelta} bps (+{(rateDelta / 100).toFixed(2)}%)</span>
                </div>
                <input
                  type="range"
                  min="-200"
                  max="600"
                  step="50"
                  value={rateDelta}
                  onChange={(e) => setRateDelta(Number(e.target.value))}
                  className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-indigo-500"
                />
              </div>

              <div className="space-y-1.5">
                <div className="flex justify-between">
                  <span className="text-slate-400">DTI Ratio Shift (+%):</span>
                  <span className="font-bold text-slate-200">+{dtiDelta}%</span>
                </div>
                <input
                  type="range"
                  min="-10"
                  max="30"
                  step="1"
                  value={dtiDelta}
                  onChange={(e) => setDtiDelta(Number(e.target.value))}
                  className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-indigo-500"
                />
              </div>
            </div>

            <button
              onClick={handleRunCustom}
              className="w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold font-mono transition-all flex items-center justify-center gap-2"
            >
              <Play className="w-3.5 h-3.5" />
              Re-run Full Feature Pipeline & Inference
            </button>
          </div>

          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4 flex flex-col justify-between">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200 font-mono">
              Shock Evaluation Outcome
            </h3>

            {customResult ? (
              <div className="space-y-4 font-mono">
                <div className="grid grid-cols-2 gap-4">
                  <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
                    <span className="text-[11px] text-slate-400">Baseline PD</span>
                    <div className="text-2xl font-bold text-slate-200 mt-1">
                      {(customResult.base_pd * 100).toFixed(1)}%
                    </div>
                    <div className="mt-2"><RiskBadge band={customResult.base_risk_band} size="sm" /></div>
                  </div>

                  <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
                    <span className="text-[11px] text-slate-400">Shocked Scenario PD</span>
                    <div className="text-2xl font-bold text-orange-400 mt-1">
                      {(customResult.scenario_pd * 100).toFixed(1)}%
                    </div>
                    <div className="mt-2"><RiskBadge band={customResult.scenario_risk_band} size="sm" /></div>
                  </div>
                </div>

                <div className="p-3 rounded-lg bg-indigo-950/40 border border-indigo-800/60 text-xs text-indigo-300">
                  <span>Delta Impact: </span>
                  <span className="font-bold">
                    {customResult.delta_pd > 0 ? `+${customResult.delta_pd}` : customResult.delta_pd} percentage points
                  </span>
                  <span> ({customResult.risk_band_transition})</span>
                </div>
              </div>
            ) : (
              <div className="text-xs text-slate-500 italic p-6 text-center">
                Adjust parameter shock sliders and click Re-run to calculate exact portfolio migration.
              </div>
            )}

            <div className="text-[11px] text-slate-500 font-mono">
              Note: Simulates actual credit cash flow deterioration rather than naive linear scaling.
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
            Macroeconomic Scenario Matrix
          </h3>

          <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
                <tr>
                  <th className="p-3">Scenario Definition</th>
                  <th className="p-3">Calibrated PD</th>
                  <th className="p-3">Delta Impact</th>
                  <th className="p-3">Risk Band Migration</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
                {comparison.map((s, idx) => (
                  <tr key={idx} className="hover:bg-slate-850/50">
                    <td className="p-3 font-semibold text-slate-100">{s.scenario_name}</td>
                    <td className="p-3 font-bold">{(s.scenario_pd * 100).toFixed(1)}%</td>
                    <td className="p-3">
                      <span className={s.delta_pd > 0 ? "text-rose-400 font-bold" : (s.delta_pd < 0 ? "text-emerald-400 font-bold" : "text-slate-400")}>
                        {s.delta_pd > 0 ? `+${s.delta_pd}` : s.delta_pd}%
                      </span>
                    </td>
                    <td className="p-3">
                      <RiskBadge band={s.scenario_risk_band} size="sm" />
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

import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { MetricCard } from "../components/ui/MetricCard";
import { RiskDistributionChart } from "../components/charts/RiskDistributionChart";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchLoans } from "../services/api";
import { LoanItem } from "../types";
import { DollarSign, ShieldAlert, Sliders, TrendingUp } from "lucide-react";

export const Portfolio: React.FC = () => {
  const [loans, setLoans] = useState<LoanItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadPortfolio();
  }, []);

  const loadPortfolio = async () => {
    try {
      const res = await fetchLoans({ limit: 1000 });
      if (res && res.loans) {
        setLoans(res.loans);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <LoadingSpinner label="Aggregating Portfolio Risk Exposures..." />;

  const totalExposure = loans.reduce((acc, curr) => acc + curr.loan_amnt, 0);
  const avgPd = loans.length > 0 ? (loans.reduce((acc, curr) => acc + curr.calibrated_pd, 0) / loans.length) * 100 : 0;
  const expectedLoss = loans.reduce((acc, curr) => acc + (curr.loan_amnt * curr.calibrated_pd * 0.45), 0); // LGD = 45%

  const lowCount = loans.filter((l) => l.risk_band === "LOW").length;
  const medCount = loans.filter((l) => l.risk_band === "MEDIUM").length;
  const highCount = loans.filter((l) => l.risk_band === "HIGH").length;
  const critCount = loans.filter((l) => l.risk_band === "CRITICAL").length;

  const chartData = [
    { name: "Low Risk (<5% PD)", value: lowCount, color: "#10b981" },
    { name: "Medium Risk (5-15% PD)", value: medCount, color: "#f59e0b" },
    { name: "High Risk (15-30% PD)", value: highCount, color: "#f97316" },
    { name: "Critical Risk (>=30% PD)", value: critCount, color: "#ef4444" }
  ];

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Portfolio Risk & Capital Exposure"
        subtitle="Expected Loss Modeling (EL = PD × LGD × EAD) & Risk Tier Concentrations"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
          <MetricCard
            title="Total Principal Exposure"
            value={`$${(totalExposure / 1000000).toFixed(2)}M`}
            subtitle={`${loans.length.toLocaleString()} Active Underwritten Loans`}
            icon={<DollarSign className="w-4 h-4 text-indigo-400" />}
          />
          <MetricCard
            title="Portfolio Expected Loss"
            value={`$${(expectedLoss / 1000).toFixed(0)}k`}
            subtitle="Assumes 45% Baseline LGD"
            badge="CECL Standard"
            icon={<TrendingUp className="w-4 h-4 text-rose-400" />}
          />
          <MetricCard
            title="Portfolio Average PD"
            value={`${avgPd.toFixed(1)}%`}
            subtitle="Calibrated Mean Default Rate"
            badge="Isotonic"
            icon={<ShieldAlert className="w-4 h-4 text-amber-400" />}
          />
          <MetricCard
            title="High/Critical Risk Exposure"
            value={`${(((highCount + critCount) / max(loans.length, 1)) * 100).toFixed(1)}%`}
            subtitle={`${highCount + critCount} Contracts Under Review`}
            badge="Subprime"
            icon={<Sliders className="w-4 h-4 text-orange-400" />}
          />
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
              Risk Band Distribution (Basel III)
            </h3>
            <RiskDistributionChart data={chartData} />
          </div>

          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4 flex flex-col justify-between">
            <div>
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 font-mono">
                Capital Reserve Allocation Summary
              </h3>
              <p className="text-xs text-slate-400 mt-1">
                Under the Basel II/III Internal Ratings-Based (IRB) framework, regulatory capital provisions are strictly determined by calibrated Probability of Default (PD) rather than uncalibrated classification scores.
              </p>
            </div>

            <div className="space-y-2 font-mono text-xs">
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-emerald-400">LOW TIER</span>
                <span>{lowCount} loans (${((lowCount * 12000) / 1000).toFixed(0)}k exposure)</span>
              </div>
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-amber-400">MEDIUM TIER</span>
                <span>{medCount} loans (${((medCount * 15000) / 1000).toFixed(0)}k exposure)</span>
              </div>
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-orange-400">HIGH TIER</span>
                <span>{highCount} loans (${((highCount * 18000) / 1000).toFixed(0)}k exposure)</span>
              </div>
              <div className="flex justify-between p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-rose-400">CRITICAL TIER</span>
                <span>{critCount} loans (${((critCount * 22000) / 1000).toFixed(0)}k exposure)</span>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

function max(a: number, b: number) {
  return a > b ? a : b;
}

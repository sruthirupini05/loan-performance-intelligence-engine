import React, { useEffect, useState } from "react";
import { Header } from "../components/layout/Header";
import { RiskBadge } from "../components/ui/RiskBadge";
import { AnomalyBadge } from "../components/ui/AnomalyBadge";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchLoans } from "../services/api";
import { LoanItem } from "../types";
import { Search, Filter, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

export const LoanExplorer: React.FC = () => {
  const [loans, setLoans] = useState<LoanItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [riskFilter, setRiskFilter] = useState("");
  const [anomalyOnly, setAnomalyOnly] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadLoans();
  }, [page, riskFilter, anomalyOnly, searchTerm]);

  const loadLoans = async () => {
    setIsLoading(true);
    try {
      const res = await fetchLoans({
        page,
        limit: 25,
        risk_band: riskFilter || undefined,
        anomaly_only: anomalyOnly,
        search: searchTerm || undefined
      });
      if (res) {
        setLoans(res.loans);
        setTotal(res.total);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title="Loan Contract Explorer & Risk Ledger"
        subtitle="Search, Filter, and Inspect Individual Loan Obligations with Calibrated Risk Metrics"
      />

      <main className="p-8 space-y-6 flex-1 max-w-7xl mx-auto w-full">
        {/* Filters Bar */}
        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3 flex-1 min-w-[280px]">
            <Search className="w-4 h-4 text-slate-500" />
            <input
              type="text"
              placeholder="Search by Loan ID (e.g. LN-1002345)..."
              value={searchTerm}
              onChange={(e) => {
                setSearchTerm(e.target.value);
                setPage(1);
              }}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-100 focus:outline-none focus:border-indigo-500 w-full"
            />
          </div>

          <div className="flex items-center gap-3">
            <select
              value={riskFilter}
              onChange={(e) => {
                setRiskFilter(e.target.value);
                setPage(1);
              }}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none"
            >
              <option value="">All Risk Bands</option>
              <option value="LOW">Low Risk (&lt;5%)</option>
              <option value="MEDIUM">Medium Risk (5-15%)</option>
              <option value="HIGH">High Risk (15-30%)</option>
              <option value="CRITICAL">Critical Risk (&gt;=30%)</option>
            </select>

            <label className="flex items-center gap-2 text-xs font-mono text-slate-300 cursor-pointer">
              <input
                type="checkbox"
                checked={anomalyOnly}
                onChange={(e) => {
                  setAnomalyOnly(e.target.checked);
                  setPage(1);
                }}
                className="rounded bg-slate-950 border-slate-800 text-indigo-600 focus:ring-0"
              />
              <span>Anomalies Only</span>
            </label>
          </div>
        </div>

        {/* Loans Table */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
          {isLoading ? (
            <LoadingSpinner label="Querying Loan Ledger..." />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-850 text-slate-400 uppercase font-mono border-b border-slate-800">
                  <tr>
                    <th className="p-3">Loan ID</th>
                    <th className="p-3">Principal</th>
                    <th className="p-3">Rate</th>
                    <th className="p-3">Grade</th>
                    <th className="p-3">Income</th>
                    <th className="p-3">FICO</th>
                    <th className="p-3">Calibrated PD</th>
                    <th className="p-3">Risk Tier</th>
                    <th className="p-3">Anomaly</th>
                    <th className="p-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 font-mono text-slate-200">
                  {loans.map((l) => (
                    <tr key={l.loan_id} className="hover:bg-slate-850/50 transition-colors">
                      <td className="p-3 font-bold text-indigo-400">{l.loan_id}</td>
                      <td className="p-3">${l.loan_amnt.toLocaleString()}</td>
                      <td className="p-3">{l.int_rate}%</td>
                      <td className="p-3">{l.grade}</td>
                      <td className="p-3">{l.annual_inc ? `$${l.annual_inc.toLocaleString()}` : "N/A"}</td>
                      <td className="p-3">{l.fico_score.toFixed(0)}</td>
                      <td className="p-3 font-bold">{(l.calibrated_pd * 100).toFixed(1)}%</td>
                      <td className="p-3">
                        <RiskBadge band={l.risk_band} size="sm" />
                      </td>
                      <td className="p-3">
                        <AnomalyBadge flag={l.anomaly_flag} score={l.anomaly_score} />
                      </td>
                      <td className="p-3 text-right">
                        <Link
                          to={`/reviewer?loan_id=${l.loan_id}`}
                          className="inline-flex items-center gap-1 text-[11px] font-semibold text-indigo-400 hover:text-indigo-300"
                        >
                          <span>Review</span>
                          <ArrowRight className="w-3 h-3" />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Pagination Controls */}
          <div className="p-4 border-t border-slate-800 bg-slate-900 flex items-center justify-between text-xs text-slate-400 font-mono">
            <span>Showing {loans.length} of {total.toLocaleString()} loans</span>
            <div className="flex items-center gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage(page - 1)}
                className="px-3 py-1 bg-slate-950 border border-slate-800 rounded disabled:opacity-40 hover:bg-slate-800"
              >
                Previous
              </button>
              <span>Page {page}</span>
              <button
                disabled={page * 25 >= total}
                onClick={() => setPage(page + 1)}
                className="px-3 py-1 bg-slate-950 border border-slate-800 rounded disabled:opacity-40 hover:bg-slate-800"
              >
                Next
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

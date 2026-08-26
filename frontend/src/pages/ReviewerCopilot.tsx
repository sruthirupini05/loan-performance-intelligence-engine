import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Header } from "../components/layout/Header";
import { RiskBadge } from "../components/ui/RiskBadge";
import { AnomalyBadge } from "../components/ui/AnomalyBadge";
import { ShapWaterfall } from "../components/charts/ShapWaterfall";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { fetchLoanDetail, fetchReviewerExplanation, sendReviewerChat } from "../services/api";
import { LoanDetail, ReviewerResponse } from "../types";
import { Bot, Send, ShieldCheck, FileCheck2 } from "lucide-react";

export const ReviewerCopilot: React.FC = () => {
  const [searchParams] = useSearchParams();
  const loanId = searchParams.get("loan_id") || "LN-10001";

  const [loan, setLoan] = useState<LoanDetail | null>(null);
  const [review, setReview] = useState<ReviewerResponse | null>(null);
  const [chatMessages, setChatMessages] = useState<Array<{ role: string; text: string }>>([]);
  const [inputMsg, setInputMsg] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSending, setIsSending] = useState(false);

  useEffect(() => {
    loadData();
  }, [loanId]);

  const loadData = async () => {
    setIsLoading(true);
    try {
      const l = await fetchLoanDetail(loanId);
      setLoan(l);
      const r = await fetchReviewerExplanation(loanId);
      setReview(r);
      setChatMessages([
        {
          role: "assistant",
          text: `Hello Underwriter. I have analyzed loan ${loanId} using our calibrated XGBoost model and SHAP explainability core. Calibrated PD is ${(l.prediction.calibrated_pd * 100).toFixed(1)}% (${l.prediction.risk_band} risk). What questions do you have?`
        }
      ]);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendChat = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMsg.trim()) return;

    const userText = inputMsg;
    setInputMsg("");
    setChatMessages((prev) => [...prev, { role: "user", text: userText }]);
    setIsSending(true);

    try {
      const resp = await sendReviewerChat(loanId, userText);
      setChatMessages((prev) => [...prev, { role: "assistant", text: resp.response }]);
    } catch (err) {
      setChatMessages((prev) => [...prev, { role: "assistant", text: "Error reaching Reviewer Copilot layer." }]);
    } finally {
      setIsSending(false);
    }
  };

  if (isLoading) return <LoadingSpinner label={`Generating Grounded Underwriting Brief for ${loanId}...`} />;

  return (
    <div className="flex-1 flex flex-col min-h-screen bg-slate-950">
      <Header
        title={`Underwriter Reviewer Copilot — ${loanId}`}
        subtitle="Auditable Risk Brief Grounded in Deterministic Model Outputs & SHAP Game Theory"
      />

      <main className="p-8 space-y-8 flex-1 max-w-7xl mx-auto w-full">
        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 grid grid-cols-1 md:grid-cols-4 gap-6 items-center">
          <div className="space-y-1">
            <span className="text-xs font-mono uppercase text-slate-400">Calibrated Default Risk</span>
            <div className="text-3xl font-bold font-mono text-slate-100">
              {((loan?.prediction.calibrated_pd ?? 0) * 100).toFixed(1)}%
            </div>
            <div className="mt-1"><RiskBadge band={loan?.prediction.risk_band || "LOW"} /></div>
          </div>

          <div className="space-y-1 font-mono text-xs text-slate-300">
            <div><span className="text-slate-500">Principal: </span>${loan?.raw_attributes.loan_amnt?.toLocaleString()}</div>
            <div><span className="text-slate-500">Income: </span>${loan?.raw_attributes.annual_inc?.toLocaleString() ?? "N/A"}</div>
            <div><span className="text-slate-500">Rate: </span>{loan?.raw_attributes.int_rate}%</div>
          </div>

          <div className="space-y-1 font-mono text-xs text-slate-300">
            <div><span className="text-slate-500">FICO: </span>{loan?.raw_attributes.fico_score ?? loan?.raw_attributes.fico_range_low}</div>
            <div><span className="text-slate-500">DTI: </span>{loan?.raw_attributes.dti}%</div>
            <div><span className="text-slate-500">Grade / Term: </span>{loan?.raw_attributes.grade} ({loan?.raw_attributes.term})</div>
          </div>

          <div className="space-y-2">
            <span className="text-xs font-mono uppercase text-slate-400">Anomaly Scan</span>
            <div><AnomalyBadge flag={loan?.anomaly.anomaly_flag || false} score={loan?.anomaly.anomaly_score} /></div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200 font-mono">
              SHAP Game-Theoretic Attribution
            </h3>
            <ShapWaterfall data={loan?.explanation.top_waterfall_contributions || []} />
          </div>

          <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4 flex flex-col justify-between">
            <div className="space-y-3 font-sans">
              <div className="flex items-center gap-2 text-xs font-mono text-indigo-400 font-bold uppercase">
                <FileCheck2 className="w-4 h-4" />
                Underwriter Executive Brief
              </div>
              <p className="text-xs text-slate-300 leading-relaxed bg-slate-950 p-3.5 rounded-xl border border-slate-800">
                {review?.executive_summary}
              </p>

              <div className="space-y-1.5 font-mono text-xs">
                <span className="text-slate-400 font-bold uppercase">Recommended Verification Questions:</span>
                <ul className="list-disc list-inside text-slate-300 space-y-1 text-[11px]">
                  {review?.reviewer_underwriting_questions.map((q, idx) => (
                    <li key={idx}>{q}</li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="text-[11px] font-mono text-slate-500 flex items-center gap-2 pt-2 border-t border-slate-800">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>Grounded in {review?.llm_model}</span>
            </div>
          </div>
        </div>

        <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-indigo-400 font-bold uppercase">
            <Bot className="w-4 h-4" />
            Reviewer Copilot Q&A
          </div>

          <div className="space-y-3 max-h-64 overflow-y-auto p-4 bg-slate-950 rounded-xl border border-slate-800 font-sans text-xs">
            {chatMessages.map((m, idx) => (
              <div key={idx} className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`p-3 rounded-xl max-w-xl ${
                    m.role === "user"
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-900 text-slate-200 border border-slate-800 font-mono"
                  }`}
                >
                  {m.text}
                </div>
              </div>
            ))}
          </div>

          <form onSubmit={handleSendChat} className="flex gap-2">
            <input
              type="text"
              placeholder="Ask Copilot (e.g., 'Why is this classified high risk?' or 'What happens if income drops?')..."
              value={inputMsg}
              onChange={(e) => setInputMsg(e.target.value)}
              className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-4 py-2 text-xs text-slate-100 focus:outline-none focus:border-indigo-500"
            />
            <button
              type="submit"
              disabled={isSending}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-white text-xs font-bold font-mono disabled:opacity-50 flex items-center gap-2"
            >
              <Send className="w-3.5 h-3.5" />
              Send
            </button>
          </form>
        </div>
      </main>
    </div>
  );
};

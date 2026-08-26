import React from "react";
import { ShieldCheck, PlayCircle } from "lucide-react";

interface Props {
  title: string;
  subtitle?: string;
  onRunDemo?: () => void;
  isLoading?: boolean;
}

export const Header: React.FC<Props> = ({ title, subtitle, onRunDemo, isLoading }) => {
  return (
    <header className="h-16 border-b border-slate-800/80 bg-slate-900/60 backdrop-blur-md px-8 flex items-center justify-between sticky top-0 z-10">
      <div>
        <h2 className="text-base font-bold text-slate-100 tracking-tight">{title}</h2>
        {subtitle && <p className="text-xs text-slate-400">{subtitle}</p>}
      </div>

      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-emerald-900/60 bg-emerald-950/40 text-emerald-400 text-xs font-mono">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Isotonic Calibrated</span>
        </div>

        {onRunDemo && (
          <button
            onClick={onRunDemo}
            disabled={isLoading}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold transition-all shadow-md shadow-indigo-950"
          >
            <PlayCircle className="w-4 h-4" />
            {isLoading ? "Running Pipeline..." : "Run Demo Pipeline"}
          </button>
        )}
      </div>
    </header>
  );
};

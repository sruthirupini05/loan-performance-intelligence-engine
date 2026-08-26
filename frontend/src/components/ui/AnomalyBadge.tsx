import React from "react";

interface Props {
  flag: boolean;
  score?: number;
}

export const AnomalyBadge: React.FC<Props> = ({ flag, score }) => {
  if (flag) {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md border border-purple-800/80 bg-purple-950/70 text-purple-300 text-xs font-mono font-medium">
        <span>⚠️</span> OUTLIER {score !== undefined && `(${score.toFixed(2)})`}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md border border-slate-800 bg-slate-900/60 text-slate-400 text-xs font-mono">
      <span>✓</span> Normal
    </span>
  );
};

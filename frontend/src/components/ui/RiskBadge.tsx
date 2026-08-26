import React from "react";
import { RiskBand } from "../../types";

interface Props {
  band: RiskBand | string;
  size?: "sm" | "md" | "lg";
}

export const RiskBadge: React.FC<Props> = ({ band, size = "md" }) => {
  const b = (band || "LOW").toUpperCase();
  
  const styles = {
    LOW: "bg-emerald-950/80 text-emerald-400 border-emerald-800/60",
    MEDIUM: "bg-amber-950/80 text-amber-400 border-amber-800/60",
    HIGH: "bg-orange-950/80 text-orange-400 border-orange-800/60",
    CRITICAL: "bg-rose-950/80 text-rose-400 border-rose-800/60"
  }[b] || "bg-slate-800 text-slate-300 border-slate-700";

  const sizeClass = {
    sm: "px-2 py-0.5 text-xs",
    md: "px-2.5 py-1 text-xs font-semibold",
    lg: "px-3 py-1.5 text-sm font-bold"
  }[size];

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-md border font-mono uppercase tracking-wider ${styles} ${sizeClass}`}>
      <span className="h-1.5 w-1.5 rounded-full bg-current animate-pulse"></span>
      {b}
    </span>
  );
};

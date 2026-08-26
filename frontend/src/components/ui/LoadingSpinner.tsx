import React from "react";

export const LoadingSpinner: React.FC<{ label?: string }> = ({ label = "Executing pipeline..." }) => (
  <div className="flex flex-col items-center justify-center p-12 space-y-4">
    <div className="w-10 h-10 border-4 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin"></div>
    <p className="text-xs font-mono text-slate-400 tracking-wider uppercase animate-pulse">{label}</p>
  </div>
);

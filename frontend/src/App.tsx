import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { Sidebar } from "./components/layout/Sidebar";
import { Overview } from "./pages/Overview";
import { DataQuality } from "./pages/DataQuality";
import { Portfolio } from "./pages/Portfolio";
import { LoanExplorer } from "./pages/LoanExplorer";
import { RiskAnalysis } from "./pages/RiskAnalysis";
import { AnomalyCenter } from "./pages/AnomalyCenter";
import { ScenarioLab } from "./pages/ScenarioLab";
import { ModelPerformance } from "./pages/ModelPerformance";
import { ModelMonitoring } from "./pages/ModelMonitoring";
import { ReviewerCopilot } from "./pages/ReviewerCopilot";
import { AuditTrail } from "./pages/AuditTrail";
import { SystemHealth } from "./pages/SystemHealth";

export const App: React.FC = () => {
  return (
    <Router>
      <div className="flex min-h-screen bg-slate-950 text-slate-100 font-sans">
        <Sidebar />
        <div className="flex-1 flex flex-col overflow-x-hidden">
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/data-quality" element={<DataQuality />} />
            <Route path="/portfolio" element={<Portfolio />} />
            <Route path="/loans" element={<LoanExplorer />} />
            <Route path="/risk-analysis" element={<RiskAnalysis />} />
            <Route path="/anomaly" element={<AnomalyCenter />} />
            <Route path="/scenarios" element={<ScenarioLab />} />
            <Route path="/models" element={<ModelPerformance />} />
            <Route path="/monitoring" element={<ModelMonitoring />} />
            <Route path="/reviewer" element={<ReviewerCopilot />} />
            <Route path="/audit" element={<AuditTrail />} />
            <Route path="/health" element={<SystemHealth />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
};

export default App;

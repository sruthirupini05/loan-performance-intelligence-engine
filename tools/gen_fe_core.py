import os

# 1. frontend/package.json
with open("frontend/package.json", "w", encoding="utf-8") as f:
    f.write('''{
  "name": "lpie-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.23.1",
    "recharts": "^2.12.7",
    "lucide-react": "^0.383.0",
    "axios": "^1.7.2",
    "clsx": "^2.1.1"
  },
  "devDependencies": {
    "@types/react": "^18.3.3",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.0",
    "typescript": "^5.4.5",
    "vite": "^5.2.13",
    "tailwindcss": "^3.4.4",
    "autoprefixer": "^10.4.19",
    "postcss": "^8.4.38"
  }
}
''')

# 2. frontend/vite.config.ts
with open("frontend/vite.config.ts", "w", encoding="utf-8") as f:
    f.write('''import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true
      }
    }
  }
});
''')

# 3. frontend/tailwind.config.js
with open("frontend/tailwind.config.js", "w", encoding="utf-8") as f:
    f.write('''/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        slate: {
          950: "#070b14",
          900: "#0b1220",
          850: "#10192d",
          800: "#16233b",
          700: "#223554"
        },
        risk: {
          low: "#10b981",     // Emerald
          medium: "#f59e0b",  // Amber
          high: "#f97316",    // Orange
          critical: "#ef4444" // Red
        }
      }
    },
  },
  plugins: [],
}
''')

# 4. frontend/postcss.config.js
with open("frontend/postcss.config.js", "w", encoding="utf-8") as f:
    f.write('''export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
''')

# 5. frontend/tsconfig.json
with open("frontend/tsconfig.json", "w", encoding="utf-8") as f:
    f.write('''{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"]
}
''')

# 6. frontend/index.html
with open("frontend/index.html", "w", encoding="utf-8") as f:
    f.write('''<!doctype html>
<html lang="en" class="dark">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🛡️</text></svg>" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>LPIE — Loan Performance Intelligence Engine</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  </head>
  <body class="bg-slate-950 text-slate-100 antialiased font-sans">
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
''')

# 7. frontend/src/index.css
with open("frontend/src/index.css", "w", encoding="utf-8") as f:
    f.write('''@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  margin: 0;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
  background-color: #070b14;
  color: #f1f5f9;
}

code, pre {
  font-family: 'JetBrains Mono', monospace;
}

/* Custom Scrollbars */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: #0b1220;
}
::-webkit-scrollbar-thumb {
  background: #223554;
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
  background: #334e77;
}
''')

# 8. frontend/src/types/index.ts
with open("frontend/src/types/index.ts", "w", encoding="utf-8") as f:
    f.write('''export type RiskBand = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";

export interface DataQualityAlert {
  severity: "CRITICAL" | "WARNING" | "INFO";
  column: string;
  affected_rows: number;
  affected_percentage: number;
  reason: string;
  recommended_action: string;
}

export interface DataQualityScore {
  overall_score: number;
  completeness: number;
  validity: number;
  consistency: number;
  uniqueness: number;
  temporal_integrity: number;
  calculation_breakdown: string;
}

export interface ColumnStats {
  name: string;
  dtype: string;
  missing_count: number;
  missing_percentage: number;
  unique_count: number;
  sample_values: string[];
  is_numeric: boolean;
  is_date: boolean;
  is_suspicious_leakage: boolean;
  mean?: number;
  std?: number;
  min?: number;
  max?: number;
  skewness?: number;
}

export interface DatasetProfile {
  dataset_id: string;
  dataset_name: string;
  row_count: number;
  column_count: number;
  duplicate_rows: number;
  duplicate_loan_ids: number;
  data_quality_score: DataQualityScore;
  alerts: DataQualityAlert[];
  column_profiles: ColumnStats[];
  target_distribution: Record<string, number>;
  correlation_pairs: Array<{ feature_1: string; feature_2: string; correlation: number }>;
}

export interface LoanItem {
  loan_id: string;
  loan_amnt: number;
  term: string;
  int_rate: number;
  installment: number;
  grade: string;
  annual_inc: number | null;
  home_ownership: string;
  dti: number | null;
  fico_score: number;
  calibrated_pd: number;
  risk_band: RiskBand;
  anomaly_score: number;
  anomaly_flag: boolean;
}

export interface LoanDetail {
  loan_id: string;
  raw_attributes: Record<string, any>;
  prediction: {
    raw_probability: number;
    calibrated_pd: number;
    risk_band: RiskBand;
    model_version: string;
    calibration_method: string;
    input_hash: string;
  };
  anomaly: {
    anomaly_score: number;
    anomaly_flag: boolean;
    reasons: string[];
  };
  explanation: {
    base_value: number;
    top_waterfall_contributions: Array<{ feature: string; shap_value: number; abs_shap: number; impact: string }>;
    top_positive_risk_factors: Array<{ feature: string; shap_value: number }>;
    top_protective_factors: Array<{ feature: string; shap_value: number }>;
  };
  audit: {
    prediction_id: string;
    timestamp: string;
    reproducible: boolean;
  };
}

export interface ScenarioResult {
  loan_id: string;
  scenario_name: string;
  base_pd: number;
  scenario_pd: number;
  delta_pd: number;
  base_risk_band: RiskBand;
  scenario_risk_band: RiskBand;
  risk_band_transition: string;
}

export interface ReviewerResponse {
  loan_id: string;
  calibrated_pd: number;
  risk_band: RiskBand;
  anomaly_score: number;
  anomaly_flag: boolean;
  executive_summary: string;
  risk_drivers_explanation: string;
  protective_factors_explanation: string;
  reviewer_underwriting_questions: string[];
  recommended_actions: string[];
  is_llm_generated: boolean;
  llm_model: string;
}
''')

# 9. frontend/src/services/api.ts
with open("frontend/src/services/api.ts", "w", encoding="utf-8") as f:
    f.write('''import axios from "axios";
import { DatasetProfile, LoanItem, LoanDetail, ScenarioResult, ReviewerResponse } from "../types";

const api = axios.create({
  baseURL: "/api",
  timeout: 30000
});

export const fetchHealth = async () => (await api.get("/health")).data;

export const fetchDatasets = async () => (await api.get("/datasets")).data;

export const fetchDatasetProfile = async (id: string): Promise<DatasetProfile> => 
  (await api.get(`/datasets/${id}/profile`)).data;

export const triggerPipeline = async (datasetId = "ds-demo") => 
  (await api.post("/jobs/pipeline", { dataset_id: datasetId })).data;

export const fetchJobStatus = async (jobId: string) => 
  (await api.get(`/jobs/${jobId}`)).data;

export const fetchLoans = async (params: { page?: number; limit?: number; risk_band?: string; anomaly_only?: boolean; search?: string }) => 
  (await api.get<{ total: number; page: number; limit: number; loans: LoanItem[] }>("/loans", { params })).data;

export const fetchLoanDetail = async (loanId: string): Promise<LoanDetail> => 
  (await api.get(`/loans/${loanId}`)).data;

export const fetchModels = async () => (await api.get("/models")).data;

export const fetchModelMetrics = async () => (await api.get("/models/metrics")).data;

export const runScenarioCompare = async (loanId: string) => 
  (await api.post<{ loan_id: string; base_pd: number; base_risk_band: string; comparison_table: ScenarioResult[] }>("/scenarios/compare", { loan_id: loanId })).data;

export const runCustomScenario = async (payload: { loan_id: string; delta_income_pct: number; delta_int_rate_bps: number; delta_dti_pct: number; delta_employment_years: number }): Promise<ScenarioResult> =>
  (await api.post("/scenarios", payload)).data;

export const fetchReviewerExplanation = async (loanId: string): Promise<ReviewerResponse> => 
  (await api.post("/reviewer/explain", { loan_id: loanId })).data;

export const sendReviewerChat = async (loanId: string, message: string) => 
  (await api.post("/reviewer/chat", { loan_id: loanId, message })).data;

export const fetchDriftReport = async () => (await api.get("/monitoring/drift")).data;

export const fetchAuditTrail = async () => (await api.get("/audit")).data;
''')

print("Frontend config, types, and api client written successfully")

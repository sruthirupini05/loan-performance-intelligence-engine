export type RiskBand = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";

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

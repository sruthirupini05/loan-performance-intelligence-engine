import axios from "axios";
import {
  DatasetProfile,
  LoanItem,
  LoanDetail,
  ScenarioResult,
  ReviewerResponse,
} from "../types";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

export const fetchHealth = async () =>
  (await api.get("/health")).data;

export const fetchDatasets = async () =>
  (await api.get("/datasets")).data;

export const fetchDatasetProfile = async (
  id: string
): Promise<DatasetProfile> =>
  (await api.get(`/datasets/${id}/profile`)).data;

export const triggerPipeline = async (
  datasetId = "ds-demo"
) =>
  (await api.post("/jobs/pipeline", {
    dataset_id: datasetId,
  })).data;

export const fetchJobStatus = async (jobId: string) =>
  (await api.get(`/jobs/${jobId}`)).data;

export const fetchLoans = async (
  params: {
    page?: number;
    limit?: number;
    risk_band?: string;
    anomaly_only?: boolean;
    search?: string;
  }
) =>
  (
    await api.get<{
      total: number;
      page: number;
      limit: number;
      loans: LoanItem[];
    }>("/loans", { params })
  ).data;

export const fetchLoanDetail = async (
  loanId: string
): Promise<LoanDetail> =>
  (await api.get(`/loans/${loanId}`)).data;

export const fetchModels = async () =>
  (await api.get("/models")).data;

export const fetchModelMetrics = async () =>
  (await api.get("/models/metrics")).data;

export const runScenarioCompare = async (
  loanId: string
) =>
  (
    await api.post<{
      loan_id: string;
      base_pd: number;
      base_risk_band: string;
      comparison_table: ScenarioResult[];
    }>("/scenarios/compare", {
      loan_id: loanId,
    })
  ).data;

export const runCustomScenario = async (
  payload: {
    loan_id: string;
    delta_income_pct: number;
    delta_int_rate_bps: number;
    delta_dti_pct: number;
    delta_employment_years: number;
  }
): Promise<ScenarioResult> =>
  (await api.post("/scenarios", payload)).data;

export const fetchReviewerExplanation = async (
  loanId: string
): Promise<ReviewerResponse> =>
  (
    await api.post("/reviewer/explain", {
      loan_id: loanId,
    })
  ).data;

export const sendReviewerChat = async (
  loanId: string,
  message: string
) =>
  (
    await api.post("/reviewer/chat", {
      loan_id: loanId,
      message,
    })
  ).data;

export const fetchDriftReport = async () =>
  (await api.get("/monitoring/drift")).data;

export const fetchAuditTrail = async () =>
  (await api.get("/audit")).data;
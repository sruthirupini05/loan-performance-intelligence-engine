# Loan Performance Intelligence Engine (LPIE) — System Architecture

## 1. High-Level Architecture Overview

LPIE is engineered as a decoupled, multi-tier financial intelligence workstation adhering to strict separation of concerns, deterministic ML execution, and auditable risk workflows:

`	ext
+-----------------------------------------------------------------------------------+
|                              Web Dashboard (Frontend)                             |
|       React 18 + TypeScript + Vite + Tailwind CSS + Recharts + Lucide Icons       |
|  [Overview] [Data Quality] [Portfolio] [Loan Explorer] [Risk Analysis] [Anomaly]  |
|     [Scenario Lab] [Model Performance] [Monitoring] [Reviewer Copilot] [Audit]   |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          | REST API / JSON / Async Polling
                                          v
+-----------------------------------------------------------------------------------+
|                               API Gateway & Service Layer                         |
|                           FastAPI + Pydantic v2 + Uvicorn                         |
|   /api/datasets   /api/jobs   /api/loans   /api/scenarios   /api/models           |
|            /api/monitoring    /api/reviewer    /api/audit    /api/health          |
+-------------------+---------------------+---------------------+-------------------+
                    |                     |                     |
                    v                     v                     v
+-----------------------+ +-------------------------+ +-----------------------------+
| Data Pipeline Engine  | | ML Intelligence Core    | | Reviewer Copilot Assistant  |
| - Ingestion (CSV/Parq)| | - XGBoost / LightGBM    | | - Google Gemini / OpenAI    |
| - Schema & Profiler   | | - Random Forest & LogReg| | - Deterministic Fallback    |
| - Leakage Detection   | | - Platt/Isotonic Calib  | | - Structured Evidence Input |
| - Quality Scorer      | | - Isolation Forest & LOF| | - Hallucination Guardrail   |
| - Clean & Imputation  | | - SHAP Game Theory (XAI)| | - Audit Trail Generator     |
+-----------+-----------+ +------------+------------+ +--------------+--------------+
            |                          |                             |
            +--------------------------+-----------------------------+
                                       |
                                       v
+-----------------------------------------------------------------------------------+
|                             Storage & Persistence Layer                           |
|       SQLAlchemy ORM (SQLite / PostgreSQL) + Parquet / Model Registry Artifacts   |
|       - datasets: metadata, row/column specs, data quality reports                |
|       - jobs: async execution states, stage progress, logs, result payloads       |
|       - predictions: calibrated PDs, risk bands, anomaly scores, SHAP vectors    |
|       - audit_records: cryptographic input hash, model version, decision logs     |
|       - models/registry/: serialized joblib artifacts & metadata JSON descriptors |
+-----------------------------------------------------------------------------------+
`

## 2. Component Specifications

### A. Data Ingestion & Profiling Pipeline (ackend/app/pipelines/)
* **Ingestion:** Parses streaming uploads and local files supporting CSV, JSON, and Apache Parquet.
* **Auto-Schema Inference:** Distinguishes numerical features, categorical levels, date intervals, and candidate identifiers without hardcoding.
* **Leakage Detection Guard:** Automatically flags and strips post-origination columns (e.g. 	otal_pymnt, 
ecoveries, last_pymnt_d, collection_recovery_fee).
* **Multi-Dimensional Data Quality Index (DQI):**
  \text{DQI} = 0.30 \cdot C + 0.25 \cdot V + 0.20 \cdot S + 0.15 \cdot U + 0.10 \cdot T
  where $=Completeness, $=Validity, $=Consistency, $=Uniqueness, $=Temporal Integrity.
* **Alert Engine:** Categorizes critical blockers (e.g., target leakage, duplicate primary keys), warnings (severe missingness, statistical outliers), and informational advisories.

### B. Machine Learning & Calibration Engine (ackend/app/ml/, ackend/app/anomaly/)
* **Feature Engineering:** Computes risk indices including Loan-to-Income, Installment-to-Income, Revolving Utilization Clipping, FICO Midpoints, Delinquency Indicators, and One-Hot Encodings.
* **Time-Aware Cohort Splitter:** Enforces strict chronologically ordered out-of-time splits (Train -> Validation -> Test).
* **Multi-Model Benchmark:** Trains and evaluates Logistic Regression (Scorecard baseline), Random Forest (Non-linear Bagging), and XGBoost (Gradient Boosting).
* **Calibration Module:** Fits Platt Scaling (Sigmoid) and Isotonic Regression against the validation cohort; evaluates Expected Calibration Error (ECE) and Brier Score.
* **Anomaly Engine:** Ensembles Isolation Forest and Local Outlier Factor (LOF) with explicit separation between credit risk and statistical anomaly.

### C. Explainability & Simulation Engine (ackend/app/explainability/, ackend/app/scenarios/)
* **SHAP Tree Explainer:** Computes local feature attribution vectors $\phi_i$ for individual loan reviews and global importance rankings.
* **Dynamic Scenario Stress Engine:** Modifies underlying borrower features, re-runs complete feature pipeline transformations, and executes calibrated inference to quantify portfolio sensitivity.

### D. Reviewer Copilot Layer (ackend/app/reviewer/)
* Receives deterministic evidence payloads (calibrated PD, risk band, anomaly flags, top SHAP contributors, scenario results).
* Enforces strict system prompt grounding with deterministic fallback when LLM API keys are unavailable.

### E. Audit & Compliance Layer (ackend/app/models/orm.py, ackend/app/api/audit.py)
* Computes SHA-256 hash of borrower input features.
* Persists full decision lineage: model version, feature pipeline version, raw probability, calibrated PD, risk tier, anomaly metrics, and timestamp.

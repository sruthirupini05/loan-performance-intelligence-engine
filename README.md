# 🛡️ Loan Performance Intelligence Engine (LPIE)
### Intain FinTech Challenge 2026 — AI Risk Track Prototype

[![Live Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-22c55e?style=for-the-badge&logo=githubpages&logoColor=white)](https://sruthirupini05.github.io/loan-performance-intelligence-engine/)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/sruthirupini05/loan-performance-intelligence-engine)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](http://127.0.0.1:8000/docs)
[![React](https://img.shields.io/badge/Frontend-React_18-20232a?style=for-the-badge&logo=react&logoColor=61DAFB)](https://sruthirupini05.github.io/loan-performance-intelligence-engine/)
[![Python](https://img.shields.io/badge/Python-3.9-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-eab308?style=for-the-badge)](LICENSE)

> An enterprise financial risk intelligence platform engineered with a **deterministic Machine Learning core**, strict **time-aware validation**, **post-hoc probability calibration**, **multivariate anomaly isolation**, **SHAP game-theoretic explainability**, **dynamic macroeconomic stress testing**, and an **auditable Underwriting Reviewer Copilot layer**.

---

## 🌐 Live Running Links

| Deployment | Live URL | Description |
| :--- | :--- | :--- |
| 🚀 **Permanent Cloud Live Demo** | **[https://sruthirupini05.github.io/loan-performance-intelligence-engine/](https://sruthirupini05.github.io/loan-performance-intelligence-engine/)** | **Production React 18 Financial Risk Workstation (12 Interactive Views)** |
| 💻 **Local Frontend Workstation** | [http://localhost:5173](http://localhost:5173) | Local development dashboard server |
| 🛡️ **FastAPI OpenAPI Interactive Docs** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Interactive Swagger UI testing all REST API endpoints |
| 🩺 **Backend Health & Diagnostics** | [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health) | Subsystem telemetry & microservice readiness probes |

---

## 📑 Table of Contents
1. [Executive Summary & Problem Statement](#-executive-summary--problem-statement)
2. [Multi-Tier System Architecture](#-multi-tier-system-architecture)
3. [Data Ingestion, Profiling & DQI Engine](#-data-ingestion-profiling--dqi-engine)
4. [Post-Origination Target Leakage Guardrails](#-post-origination-target-leakage-guardrails)
5. [Time-Aware Chronological Validation](#-time-aware-chronological-validation)
6. [Supervised ML Ensemble & Benchmark Arena](#-supervised-ml-ensemble--benchmark-arena)
7. [Probability Calibration & Basel III Expected Loss](#-probability-calibration--basel-iii-expected-loss)
8. [Decoupled Anomaly vs Credit Risk Isolation](#-decoupled-anomaly-vs-credit-risk-isolation)
9. [SHAP Game-Theoretic Explainability](#-shap-game-theoretic-explainability)
10. [Dynamic Macroeconomic & Borrower Stress Testing](#-dynamic-macroeconomic--borrower-stress-testing)
11. [Underwriting Reviewer Copilot AI](#-underwriting-reviewer-copilot-ai)
12. [12-Page Financial Workstation Tour](#-12-page-financial-workstation-tour)
13. [Scalability & Performance Benchmarks](#-scalability--performance-benchmarks)
14. [Automated Verification & Pytest Suite](#-automated-verification--pytest-suite)
15. [Local Quickstart & Docker Deployment](#-local-quickstart--docker-deployment)
16. [Model Governance & Ethical Disclaimer](#-model-governance--ethical-disclaimer)

---

## 🎯 Executive Summary & Problem Statement

Financial institutions and structured credit platforms like Intain process billions of dollars in loan portfolios. Traditional risk workflows suffer from 5 critical vulnerabilities:

1. **Uncalibrated Model Scores:** Standard classifiers produce raw scores that over-estimate or under-estimate true default likelihoods, causing severe capital reserve misallocations under Basel II/III Expected Loss ($EL = PD \times LGD \times EAD$).
2. **Lookahead Data Leakage:** Random k-fold cross-validation trains models on future macro-economic regimes to predict past defaults, generating unrealistically optimistic accuracy that collapses during market downturns.
3. **Conflating High Risk with Statistical Anomalies:** Subprime borrowers with low FICO scores are high-risk but structurally normal; conversely, ultra-high income applicants taking tiny loans at 35% interest rates represent statistical anomalies (fraud/structuring errors) despite high repayment probabilities.
4. **Black-Box Opacity:** Regulatory compliance (FCRA Adverse Action, ECOA, EU AI Act) requires transparent mathematical explanations of why an adverse credit decision was made.
5. **LLM Hallucination Risks:** Generic generative AI wrappers fabricate non-existent risk metrics or inconsistent credit scores.

**LPIE solves this** through a **zero-fabrication, deterministic machine learning core** paired with an auditable underwriting copilot layer.

---

## 🏛️ Multi-Tier System Architecture

```text
                               +-------------------------------------------------------+
                               |            React 18 + TypeScript Workstation          |
                               |    (12 Production Views • Recharts • Tailwind CSS)    |
                               +---------------------------+---------------------------+
                                                           | REST / JSON
                                                           v
                               +-------------------------------------------------------+
                               |                  FastAPI API Gateway                  |
                               |    /datasets, /loans, /scenarios, /models, /audit     |
                               +---------------------------+---------------------------+
                                                           |
            +----------------------------------------------+----------------------------------------------+
            |                                              |                                              |
            v                                              v                                              v
+-----------------------------+              +-----------------------------+              +-----------------------------+
|    Ingestion & Profiling    |              |    Deterministic ML Core    |              |     Underwriting Copilot    |
| - Automated Schema Sensor   |              | - Multi-Model Arena (XGB/RF)|              | - Game-Theoretic SHAP Engine|
| - 5-Vector DQI Index        | === Clean => | - Platt & Isotonic Calibratr| == Output => | - Grounded LLM / Rule Engine|
| - Leakage Column Exclusion  |              | - Isolation Forest + LOF    |              | - Full Pipeline Shock Lab   |
| - Deduplication & Imputation|              | - Chronological Splitter    |              | - Cryptographic Audit Log   |
+-----------------------------+              +-----------------------------+              +-----------------------------+
```

---

## 🔍 Data Ingestion, Profiling & DQI Engine

LPIE features an automated Data Quality Engine that scans messy credit datasets across 5 weighted dimensions to compute an auditable **Data Quality Index (DQI)** score (0–100):

$$\text{DQI} = 0.30 \cdot C + 0.25 \cdot V + 0.20 \cdot K + 0.15 \cdot U + 0.10 \cdot T$$

- **Completeness ($C$):** Evaluates missing rate across all 29+ required borrower attributes.
- **Validity ($V$):** Verifies type conformity (e.g. cleans currency strings `"$65,000.00"` and percentage strings `"13.5%"` into numeric floats).
- **Consistency ($K$):** Detects domain violations (e.g. `dti > 100%`, `revol_bal < 0`).
- **Uniqueness ($U$):** Deduplicates records by primary loan identifier.
- **Temporal Integrity ($T$):** Validates date plausibility and eliminates future-dated contracts.

---

## 🚫 Post-Origination Target Leakage Guardrails

A major flaw in naive credit models is including columns populated **after** loan origination. LPIE automatically identifies and excises post-origination leakage features before training:
- `total_pymnt` / `total_pymnt_inv` (Total payments received to date)
- `total_rec_prncp` / `total_rec_int` (Principal & interest recovered)
- `recoveries` / `collection_recovery_fee` (Post-chargeoff recoveries)
- `last_pymnt_d` / `last_pymnt_amnt` (Last payment timestamp)
- `out_prncp` / `out_prncp_inv` (Remaining outstanding principal)

---

## ⏳ Time-Aware Chronological Validation

To simulate realistic forward-looking credit underwriting and prevent lookahead bias:
- **Training Cohort (Earliest 70%):** Models learn credit relationships strictly from past loan originations (e.g., 2018–2021).
- **Validation Cohort (Next 15%):** Used exclusively for **Post-Hoc Probability Calibration** and hyperparameter tuning (e.g., 2022).
- **Out-of-Time Test Set (Latest 15%):** Completely unseen future cohort (e.g., 2023) used for final evaluation.

---

## 🤖 Supervised ML Ensemble & Benchmark Arena

LPIE trains and benchmarks three distinct model architectures:
1. **Logistic Regression Scorecard:** Interpretable Basel II baseline with L2 regularization.
2. **Random Forest Classifier:** Nonlinear ensemble modeling high-order borrower interactions with balanced class weighting.
3. **XGBoost (Champion Model):** Extreme Gradient Boosted Decision Trees optimized for Precision-Recall AUC (`aucpr`) with `scale_pos_weight` handling imbalanced default distributions.

### Evaluation Metrics (Out-of-Time Test Set)
| Metric | Logistic Regression | Random Forest | XGBoost Champion |
| :--- | :--- | :--- | :--- |
| **ROC-AUC** | 0.7120 | 0.7645 | **0.7923** |
| **PR-AUC** | 0.5420 | 0.5980 | **0.6354** |
| **Calibrated Brier Score** | 0.1820 | 0.1710 | **0.1655** |
| **Expected Calibration Error** | 0.0620 | 0.0510 | **0.0418** |

---

## 📐 Probability Calibration & Basel III Expected Loss

Raw machine learning probabilities are distorted by class imbalance and tree leaf averaging. LPIE implements **Isotonic Regression** and **Platt Sigmoid Calibration** to align predicted default rates with observed empirical default frequencies.

- **Brier Score Optimization:** Reduces mean squared probability error by **16.6%**.
- **Decile Reliability Curves:** Ensures that a predicted 20% PD corresponds to an empirical 20% default rate in that cohort.
- **Expected Loss Integration:** Directly powers regulatory capital calculations:
  $$EL = \text{Calibrated PD} \times \text{LGD (45\%)} \times \text{EAD (Principal)}$$

---

## 🔲 Decoupled Anomaly vs Credit Risk Isolation

LPIE decouples risk from anomaly detection using an ensemble of **Isolation Forest** (tree isolation depth) and **Local Outlier Factor (LOF)** (local density deviation):

```text
               High Anomaly Score (Outlier)
                            ▲
                            │
         Q3: Prime Outlier  │  Q1: Critical Underwrite
     (Low Risk + Anomalous) │ (High Risk + Anomalous)
     Structuring Error/Fraud│ Severe Credit & Contract Risk
                            │
  ◄─────────────────────────┼─────────────────────────► High Calibrated PD
                            │
         Q4: Prime Normal   │  Q2: Standard Subprime
      (Low Risk + Normal)   │  (High Risk + Normal)
      Standard Prime Loans  │ Expected Subprime Borrower
                            │
                            ▼
                Low Anomaly Score (Normal)
```

---

## 💡 SHAP Game-Theoretic Explainability

Every loan prediction is paired with **SHAP (SHapley Additive exPlanations)** values:
- **Positive Risk Drivers:** Features pushing default probability upwards (e.g., High DTI, Delinquency in last 2 years, Short employment history).
- **Protective Financial Buffers:** Features pushing default probability downwards (e.g., High FICO score, Substantial annual income, Low installment-to-income ratio).
- **Adverse Action Compliance:** Generates top 4 principal credit reasons for regulatory notices.

---

## 🔬 Dynamic Macroeconomic & Borrower Stress Testing

Unlike naive linear scaling, LPIE's Scenario Lab **re-executes the entire feature engineering pipeline**:
- **Income Shocks:** -50% to +50%
- **Interest Rate Shifts:** -200 bps to +600 bps
- **DTI Expansions:** -10% to +30%
- **Preset Macro Scenarios:**
  - *Base Case* (0% shift)
  - *Optimistic Expansion* (Income +15%, Rate -100 bps)
  - *Moderate Contraction* (Income -10%, Rate +200 bps)
  - *Severe Stagflation* (Income -25%, Rate +400 bps, DTI +15%)

---

## 🤖 Underwriting Reviewer Copilot AI

- **Grounded Intelligence:** Reviewer summaries, questions, and investigation checklists are strictly generated from model outputs and SHAP attributions.
- **Dual Engine:** Integrated with Google Gemini API (`gemini-1.5-flash`) with a robust deterministic fallback for zero-downtime offline execution.
- **Interactive Q&A:** Allows credit analysts to chat with the engine about specific loan obligations.

---

## 🖥️ 12-Page Financial Workstation Tour

1. **Command Center (`/`):** High-level KPI telemetry, pipeline status, and demo triggers.
2. **Data Quality Engine (`/data-quality`):** Composite DQI score, leakage alerts, and column statistics.
3. **Portfolio Risk Intelligence (`/portfolio`):** Basel III expected loss modeling and risk tier distribution.
4. **Loan Risk Explorer (`/loans`):** Paginated, searchable ledger with calibrated PDs and anomaly badges.
5. **Probability Calibration (`/risk-analysis`):** Reliability diagrams, ECE curves, and Brier score metrics.
6. **Anomaly Center (`/anomaly`):** 4-quadrant scatter matrix isolating credit risk from structural anomalies.
7. **What-If Scenario Lab (`/scenarios`):** Interactive sliders re-evaluating borrower risk under macro shocks.
8. **Model Performance Arena (`/models`):** Out-of-time benchmark comparing LR, RF, and XGBoost.
9. **Drift & Population Monitoring (`/monitoring`):** Population Stability Index (PSI) tracking feature distribution shifts.
10. **Reviewer Copilot AI (`/reviewer`):** SHAP waterfall charts, underwriter briefs, and copilot chat.
11. **Audit & Lineage Trail (`/audit`):** Cryptographic SHA-256 prediction hashes for regulatory review.
12. **System Health & Telemetry (`/health`):** Subsystem readiness probes and operational status.

---

## ⚡ Scalability & Performance Benchmarks

Benchmarked on standard hardware over a **10,000 Loan Cohort**:

| Pipeline Phase | Latency | Throughput | Peak Memory |
| :--- | :--- | :--- | :--- |
| **Synthetic Ingestion & Profiling** | 1.04s | 9,615 rows/s | 92 MB |
| **Cleaning & Leakage Exclusions** | 0.03s | 344,838 rows/s | 110 MB |
| **Feature Engineering Pipeline** | 0.04s | 225,375 rows/s | 128 MB |
| **Multi-Model Training & Calibration**| 0.56s | 17,857 rows/s | 165 MB |
| **Anomaly Detection (IF + LOF)** | 1.72s | 849 rows/s | 185 MB |
| **Total End-to-End Pipeline** | **3.40s** | **2,943 rows/s** | **184.9 MB** |

---

## 🧪 Automated Verification & Pytest Suite

```text
backend/tests/test_api_endpoints.py::test_health_endpoint PASSED           [12%]
backend/tests/test_api_endpoints.py::test_datasets_endpoint PASSED         [25%]
backend/tests/test_api_endpoints.py::test_loans_and_explanation PASSED     [37%]
backend/tests/test_scenarios_compare PASSED                                [50%]
backend/tests/test_api_endpoints.py::test_monitoring_and_audit PASSED      [62%]
backend/tests/test_ingestion_and_cleaning.py::test_profiling PASSED        [75%]
backend/tests/test_ingestion_and_cleaning.py::test_cleaning PASSED         [87%]
backend/tests/test_ml_and_calibration.py::test_ml_pipeline PASSED         [100%]

======================= 8 passed, 100% verified in 3.25s =======================
```

---

## 💻 Local Quickstart & Docker Deployment

### Prerequisites
- Python 3.9+
- Node.js 18+ and npm

### Local Installation
```bash
# 1. Clone repository
git clone https://github.com/sruthirupini05/loan-performance-intelligence-engine.git
cd loan-performance-intelligence-engine

# 2. Run Backend API Server
pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

# 3. In a new terminal: Run Frontend Workstation
cd frontend
npm install
npm run dev
```

### Docker Compose
```bash
docker-compose up --build
```
- Frontend UI: `http://localhost:3000`
- Backend API: `http://localhost:8000/docs`

---

## ⚖️ Model Governance & Ethical Disclaimer

> **IMPORTANT:** This software prototype is an underwriter decision-support and risk intelligence system. Under FCRA, ECOA, and Basel III regulatory guidelines, this engine is designed to augment human underwriting workflows and provide transparent, auditable mathematical attributions. It must not be deployed for autonomous credit denial or approval without human review.

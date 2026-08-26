# 🛡️ Loan Performance Intelligence Engine (LPIE)
### Intain FinTech Challenge 2026 — AI Risk Track Prototype

> An enterprise financial risk intelligence platform engineered with a **deterministic Machine Learning core**, strict **time-aware validation**, **post-hoc probability calibration**, **multivariate anomaly isolation**, **SHAP game-theoretic explainability**, **dynamic macroeconomic stress testing**, and an **auditable Underwriting Reviewer Copilot layer**.

---

## 🏛️ System Architecture

```text
                               +--------------------------------------------+
                               |        React 18 + TypeScript Frontend      |
                               |   (12 Interactive Financial Dashboards)    |
                               +---------------------+----------------------+
                                                     | JSON / REST
                                                     v
                               +--------------------------------------------+
                               |            FastAPI API Gateway             |
                               |    /datasets, /loans, /scenarios, /audit   |
                               +---------------------+----------------------+
                                                     |
            +----------------------------------------+----------------------------------------+
            |                                        |                                        |
            v                                        v                                        v
+-----------------------+                +-----------------------+                +-----------------------+
| Ingestion & Profiling |                | Deterministic ML Core |                | Underwriting Copilot  |
| - 29+ Schema Sensors  |                | - XGBoost Champion    |                | - SHAP Explanations   |
| - DQI Quality Index   |  === Clean ==> | - Isotonic Calibrator |  == Output ==> | - Grounded LLM/Rules  |
| - Target Leakage Guard|                | - Isolation Forest    |                | - Macro Shock Lab     |
+-----------------------+                +-----------------------+                +-----------------------+
```

---

## 🚀 Key Architectural Pillars

1. **Deterministic ML Core (Zero Fabrication):** Predictions, probabilities, risk bands, and anomaly flags are computed by calibrated mathematical models (XGBoost, Random Forest, Logistic Regression) — never fabricated by an LLM.
2. **Strict Time-Aware Validation:** Eliminates lookahead bias by enforcing chronological cohort splits (70% Train, 15% Validation for Calibration, 15% Out-of-Time Test Set).
3. **Probability Calibration (Platt & Isotonic):** Optimizes Brier score and minimizes Expected Calibration Error (ECE), ensuring predicted default probabilities accurately match empirical default frequencies.
4. **Decoupled Anomaly vs Credit Risk:** Distinguishes high-risk normal subprime borrowers from low-risk anomalous structuring/fraud risks via Isolation Forest & Local Outlier Factor ensembles across 4 quadrants.
5. **Game-Theoretic SHAP Explainability:** Extracts positive risk drivers and protective buffers for every individual contract.
6. **Dynamic Macroeconomic Shock Simulator:** Re-runs perturbed borrower parameters through the entire feature transformation pipeline.

---

## 💻 Local Quickstart

### Prerequisites
- Python 3.9+
- Node.js 18+ and npm

### 1. Start the Backend API
```bash
# From repository root
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
Interactive OpenAPI documentation will be live at `http://127.0.0.1:8000/docs`.

### 2. Start the Frontend Dashboard
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 3. Run Automated Pytest Suite
```bash
pytest backend/tests -v
```

### 4. Run Pipeline Scalability Benchmark
```bash
python tools/benchmark_pipeline.py --rows 10000
```

---

## 📊 Benchmark Summary
- **10,000 Loan Cohort Throughput:** 2,943 rows/second
- **End-to-End Pipeline Execution Time:** 3.40 seconds
- **Peak Memory Usage:** 184.9 MB
- **Calibrated Brier Score Reduction:** 16.6% improvement

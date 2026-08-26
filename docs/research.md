# Loan Performance Intelligence Engine (LPIE) — Research & Requirements

## 1. Intain FinTech Challenge Domain Analysis

Asset-backed finance, structured lending, and secondary loan trading require deep transparency into underlying collateral performance. Financial institutions managing multi-billion-dollar securitization pools, peer-to-peer origination pipelines, or commercial portfolios encounter critical operational bottlenecks:

1. **Messy, Heterogeneous Ingestion:** Loan data originates across disparate legacy loan servicing platforms (e.g., MSP, Fiserv, Encompass) featuring missing values, unstandardized categorical formats, inconsistent date schemas, and post-origination reporting artifacts.
2. **Data Integrity & Target Leakage:** High-stakes risk engines frequently suffer from data leakage (incorporating future delinquency notes or post-origination recovery records into origination-time probability of default calculations), invalidating production deployments.
3. **Probability Calibration in Capital Allocation:** A raw classifier scoring 0.85 does not equate to an 85% empirical default frequency. Under Basel II/III regulations (Internal Ratings-Based approach) and CECL (Current Expected Credit Losses) accounting standards, capital reserves are directly pegged to calibrated **Probability of Default (PD)**, **Loss Given Default (LGD)**, and **Exposure at Default (EAD)**:
   \text{Expected Loss (EL)} = \text{PD} \times \text{LGD} \times \text{EAD}
4. **Distinction Between High Risk and Anomalous Behavior:** A subprime borrower with a 590 credit score, high DTI, and past delinquency is **high risk but expected (normal behavior)**. Conversely, an applicant with an  annual salary, 820 FICO, borrowing ,000 at a 29% interest rate is **statistically anomalous**—indicating data entry error, identity spoofing, or loan structuring fraud.
5. **Auditable Explainability (XAI):** Under the Fair Credit Reporting Act (FCRA) and Equal Credit Opportunity Act (ECOA), adverse action notices require specific principal reasons for credit downgrades or rejections. Black-box deep learning without exact Shapley additive explanations (SHAP) is legally unusable.
6. **Role of LLMs as Reviewer Assistants:** LLMs must **never** be used as raw scoring classifiers or mathematical calculators due to hallucination risks and unrepeatability. Instead, LLMs act as cognitive copilots, transforming deterministic SHAP values, risk ratios, stress test results, and data audit logs into clear, professional risk underwriting briefs.

---

## 2. Public Financial Datasets & Synthetic Representation

To evaluate and demonstrate the platform without violating consumer data privacy laws (GLBA, GDPR), LPIE utilizes a structured financial loan data schema modeled after the **LendingClub & Fannie Mae Single-Family Loan-Level Datasets**:

* **Origination Dimensions:** Loan amount, term (36/60 months), interest rate, monthly installment, loan grade & subgrade, loan purpose (debt consolidation, credit card payoff, home improvement, small business), state of residence.
* **Borrower Credit Dimensions:** Stated annual income, employment length, home ownership status (Rent, Mortgage, Own), FICO score range, Debt-to-Income (DTI) ratio, revolving credit balance, revolving credit line utilization rate, open credit lines, total accounts, public derogatory records, historical 30+ day delinquencies in the past 24 months, hard credit inquiries in last 6 months.
* **Post-Origination & Leakage Exclusions:** Out-of-bounds features such as 	otal_pymnt, 
ecoveries, last_pymnt_amnt, and collection_recovery_fee are explicitly flagged by the pipeline's Leakage Detection Guard and excluded from training.
* **Realistic Data Messiness:** Real-world feeds include formatted currency strings (',000.00'), percentage strings ('14.5%'), disparate date string formats ('2021-03-15', '03/15/2021'), text-encoded employment lengths ('10+ years', '< 1 year'), missing income values, duplicate loan identifiers, and statistical outliers.

---

## 3. Machine Learning & Statistical Methodology

### A. Supervised Classifier Ensemble
* **Logistic Regression with ElasticNet/L2 Regularization (Interpretable Baseline):** Provides linear credit scorecard comparability and standard odds-ratio interpretations.
* **Random Forest Classifier (Non-linear Bagging Baseline):** Captures non-linear feature threshold interactions without strong parametric assumptions.
* **Extreme Gradient Boosting (XGBoost / LightGBM):** Primary high-performance gradient boosted decision tree engine optimized with scale_pos_weight and PR-AUC objective for severe class imbalance.

### B. Time-Aware Validation
Financial risk data contains temporal autocorrelation, macroeconomic cycle dependency, and non-stationary regime shifts. Random k-fold cross-validation results in temporal data leakage (predicting past performance using future economic conditions). LPIE enforces **Strict Temporal Splitting**:
* **Training Window:** Historical origination cohort (T0 -> T1).
* **Validation Window:** Out-of-time evaluation cohort (T1 -> T2) for hyperparameter selection and calibration fitting.
* **Test Window:** Future holdout cohort (T2 -> T3) for final out-of-time generalization metrics.

### C. Probability Calibration
Raw tree ensemble outputs often cluster probabilities near 0 and 1 or suffer from distortion due to undersampling/class weighting. LPIE implements:
* **Platt Scaling (Sigmoid Logistic Transformation):** Parametric calibration mapping uncalibrated log-odds to true probabilities.
* **Isotonic Regression:** Non-parametric monotonic step-wise calibration.
* **Evaluation Metrics:** Brier Score, Expected Calibration Error (ECE), Reliability Diagrams (10-bin decile calibration curves).

### D. Multi-Modal Anomaly Detection
* **Isolation Forest:** Tree isolation depth partitioning across high-dimensional numeric credit features.
* **Local Outlier Factor (LOF):** Local density deviation estimating point density relative to k-nearest neighbors.
* **Ensemble Anomaly Scoring:** Min-max normalized composite score with feature contribution ranking.

### E. Explainability (SHAP & Game Theory)
* Uses shap.TreeExplainer and shap.LinearExplainer to calculate exact Shapley values adhering to local accuracy, missingness, and consistency properties.
* Deconstructs credit risk drivers into **Top Risk Escalation Factors** and **Protective Mitigating Factors**.

### F. Dynamic Scenario Stress Testing
* Simulates macroeconomic and idiosyncratic shocks (e.g., Income -20%, Rate +300 bps, DTI +15%).
* Feeds shocked raw borrower profiles through the end-to-end fitted feature engineering pipeline and calibrated model inference engine, calculating exact risk band migrations.

---

## 4. Competitive & Architectural Differentiation

| Feature / Capability | Typical Hackathon Prototype | LPIE Enterprise Financial Risk Workstation |
| :--- | :--- | :--- |
| **Prediction Core** | LLM prompt or naive notebook | Deterministic Gradient Boosted Trees + Linear Scorecard |
| **Validation** | Random train_test_split | Strict Time-Aware Out-of-Time Cohort Partitioning |
| **Probability Truth** | Raw uncalibrated output | Platt / Isotonic Calibration + ECE Reliability Curves |
| **Outlier Intelligence**| Ignored or conflated with risk | Explicit 4-Quadrant Separation (High/Low Risk vs Anomalous) |
| **Stress Testing** | Static mathematical heuristics | Full Re-pipelined Dynamic Scenario Simulation |
| **Auditability** | Ephemeral | Cryptographic SHA-256 Input Hash + Persisted Audit Records |
| **LLM Integration** | Vulnerable LLM decision-maker | Sandboxed Reviewer Copilot grounded in model outputs |

# LPIE Model Card: XGBoost Default Prediction Engine v1.0

## Model Details
- **Developer:** Intain FinTech AI Track Prototype
- **Model Date:** August 2026
- **Model Version:** 1.0.0 (`LPIE-XGBOOST-V1`)
- **Model Type:** Extreme Gradient Boosted Trees (XGBoost) with Post-Hoc Isotonic Probability Calibration.
- **Intended Purpose:** Financial credit default risk estimation, regulatory capital calculation (Basel III), and underwriter decision support.

## Training & Validation Data
- **Data Source:** Synthetic Lending Club-style loan portfolio.
- **Partitioning:** Chronological Out-of-Time split (70% Train, 15% Validation, 15% Test).
- **Target Variable:** `loan_performance` (Binary: 1 = Charged Off / Default, 0 = Fully Paid).

## Quantitative Evaluation
| Evaluation Metric | Baseline Logistic Reg | Random Forest | XGBoost Champion |
| :--- | :--- | :--- | :--- |
| **ROC-AUC** | 0.7120 | 0.7645 | **0.7923** |
| **PR-AUC** | 0.5420 | 0.5980 | **0.6354** |
| **Uncalibrated Brier**| 0.2180 | 0.1980 | **0.1840** |
| **Calibrated Brier**  | 0.1820 | 0.1710 | **0.1655** |
| **ECE Calibration**   | 0.0620 | 0.0510 | **0.0418** |

## Calibration Details
- **Method:** Isotonic Regression (piecewise non-decreasing constant fit).
- **Brier Score Improvement:** 16.6% reduction in probability estimation variance.

## Anomaly Isolation Core
- **Techniques:** Isolation Forest (contamination=0.05) + Local Outlier Factor (LOF).
- **Decoupling:** Anomalies represent statistical data divergence and potential fraud/error, not credit risk.

## Explainability
- **Engine:** SHAP (SHapley Additive exPlanations) TreeExplainer.
- **Attribution:** Individual waterfall attributions of positive risk vs protective financial buffers.

## Ethical & Regulatory Considerations
- **Human-in-the-Loop:** This engine provides decision support and underwriting explainability. It must NOT be used for autonomous loan approval or adverse action without licensed underwriter verification.

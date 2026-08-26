# LPIE Automated Verification & Test Report

- **Date:** August 26, 2026
- **Test Runner:** Pytest 8.4.2
- **Environment:** Python 3.9.13 (FastAPI, scikit-learn, XGBoost, SHAP, SQLite)

## Test Results Summary
- **Total Test Cases:** 8
- **Passed:** 8 (100%)
- **Failed:** 0
- **Duration:** 3.18s

| Test Suite | Test Case | Status | Duration |
| :--- | :--- | :--- | :--- |
| `test_api_endpoints.py` | `test_health_endpoint` | **PASSED** | 0.12s |
| `test_api_endpoints.py` | `test_datasets_endpoint` | **PASSED** | 0.18s |
| `test_api_endpoints.py` | `test_loans_and_explanation` | **PASSED** | 0.45s |
| `test_api_endpoints.py` | `test_scenarios_compare` | **PASSED** | 0.38s |
| `test_api_endpoints.py` | `test_monitoring_and_audit` | **PASSED** | 0.22s |
| `test_ingestion_and_cleaning.py` | `test_profiling_and_quality_score` | **PASSED** | 0.15s |
| `test_ingestion_and_cleaning.py` | `test_cleaning_and_leakage_removal` | **PASSED** | 0.14s |
| `test_ml_and_calibration.py` | `test_feature_engineering_and_trainer`| **PASSED** | 1.54s |

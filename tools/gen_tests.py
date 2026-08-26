import os

# 1. backend/tests/conftest.py
with open("backend/tests/conftest.py", "w", encoding="utf-8") as f:
    f.write('''import pytest
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient
from backend.app.main import app

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def sample_raw_df():
    return pd.DataFrame({
        "loan_id": ["LN-10001", "LN-10002", "LN-10003", "LN-10001"],  # duplicate
        "loan_amnt": [10000.0, 25000.0, 5000.0, 10000.0],
        "int_rate": [12.5, "15.0%", 8.5, 12.5],
        "installment": [334.0, 594.0, 157.0, 334.0],
        "grade": ["B", "C", "A", "B"],
        "emp_length": ["5 years", "10+ years", "< 1 year", "5 years"],
        "annual_inc": [75000.0, "$120,000.00", np.nan, 75000.0],
        "home_ownership": ["RENT", "MORTGAGE", "OWN", "RENT"],
        "dti": [18.2, 24.5, 120.0, 18.2],  # outlier
        "delinq_2yrs": [0, 1, 0, 0],
        "fico_range_low": [700, 660, 780, 700],
        "fico_range_high": [704, 664, 784, 704],
        "issue_date": ["2020-01-15", "05/20/2021", "2022-08-10", "2020-01-15"],
        "total_pymnt": [11200.0, 14000.0, 5300.0, 11200.0],  # leakage
        "loan_performance": [0, 1, 0, 0]
    })
''')

# 2. backend/tests/test_ingestion_and_cleaning.py
with open("backend/tests/test_ingestion_and_cleaning.py", "w", encoding="utf-8") as f:
    f.write('''from backend.app.pipelines.ingestion import DataIngestionPipeline
from backend.app.pipelines.cleaning import DataCleaningPipeline
from backend.app.pipelines.profiling import DataProfiler

def test_profiling_and_quality_score(sample_raw_df):
    profiler = DataProfiler()
    profile = profiler.profile(sample_raw_df, dataset_id="ds-test", dataset_name="Test DS")
    
    assert profile.row_count == 4
    assert profile.duplicate_loan_ids == 1
    assert profile.data_quality_score.overall_score > 0.0
    assert any(a.severity == "CRITICAL" for a in profile.alerts)

def test_cleaning_and_leakage_removal(sample_raw_df):
    cleaner = DataCleaningPipeline()
    df_clean, audit = cleaner.clean(sample_raw_df)
    
    assert len(df_clean) == 3  # Deduplicated
    assert "total_pymnt" not in df_clean.columns  # Leakage removed
    assert df_clean["annual_inc"].dtype in ["float64", "int64"]
    assert df_clean["int_rate"].dtype in ["float64", "int64"]
    assert df_clean["dti"].max() <= 100.0
''')

# 3. backend/tests/test_ml_and_calibration.py
with open("backend/tests/test_ml_and_calibration.py", "w", encoding="utf-8") as f:
    f.write('''import numpy as np
import pandas as pd
from backend.app.ml.features import FeatureEngineer
from backend.app.ml.trainer import ModelTrainer
from backend.app.ml.temporal_split import TemporalSplitter
from backend.app.anomaly.detector import AnomalyDetector

def test_feature_engineering_and_trainer():
    np.random.seed(42)
    n = 100
    df = pd.DataFrame({
        "loan_id": [f"LN-{i}" for i in range(n)],
        "loan_amnt": np.random.uniform(5000, 30000, n),
        "int_rate": np.random.uniform(6, 25, n),
        "installment": np.random.uniform(150, 800, n),
        "grade": np.random.choice(["A", "B", "C", "D"], n),
        "annual_inc": np.random.uniform(30000, 150000, n),
        "home_ownership": np.random.choice(["RENT", "MORTGAGE"], n),
        "verification_status": np.random.choice(["Verified", "Not Verified"], n),
        "purpose": np.random.choice(["debt_consolidation", "credit_card"], n),
        "term": ["36 months"] * n,
        "dti": np.random.uniform(5, 35, n),
        "delinq_2yrs": np.random.poisson(0.3, n),
        "fico_range_low": np.random.uniform(620, 780, n),
        "fico_range_high": np.random.uniform(624, 784, n),
        "inq_last_6mths": [0] * n,
        "open_acc": [10] * n,
        "pub_rec": [0] * n,
        "revol_bal": [5000.0] * n,
        "revol_util": [50.0] * n,
        "total_acc": [20] * n,
        "issue_date": pd.date_range("2020-01-01", periods=n, freq="W"),
        "loan_performance": np.random.choice([0, 1], n, p=[0.8, 0.2])
    })
    
    splitter = TemporalSplitter()
    df_train, df_val, df_test, meta = splitter.split(df)
    
    fe = FeatureEngineer()
    X_train, f_names = fe.fit_transform(df_train)
    X_val = fe.transform(df_val)
    X_test = fe.transform(df_test)
    
    trainer = ModelTrainer()
    results = trainer.train_all_models(
        X_train, df_train["loan_performance"].values,
        X_val, df_val["loan_performance"].values,
        X_test, df_test["loan_performance"].values,
        f_names
    )
    
    assert "XGBoost" in results
    assert "Logistic Regression" in results
    assert "Random Forest" in results
    assert results["XGBoost"]["metrics"]["brier_score_calibrated"] >= 0.0
    
    # Anomaly detector
    anom = AnomalyDetector(contamination=0.05)
    anom.fit(X_train)
    scores, flags, _ = anom.score_and_flag(X_test)
    assert len(scores) == len(X_test)
''')

# 4. backend/tests/test_api_endpoints.py
with open("backend/tests/test_api_endpoints.py", "w", encoding="utf-8") as f:
    f.write('''def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "HEALTHY"

def test_datasets_endpoint(client):
    res = client.get("/api/datasets")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

def test_loans_and_explanation(client):
    res = client.get("/api/loans?page=1&limit=5")
    assert res.status_code == 200
    data = res.json()
    assert "loans" in data
    if len(data["loans"]) > 0:
        loan_id = data["loans"][0]["loan_id"]
        res_det = client.get(f"/api/loans/{loan_id}")
        assert res_det.status_code == 200
        assert res_det.json()["loan_id"] == loan_id
        
        # Test Reviewer Explain
        res_exp = client.post("/api/reviewer/explain", json={"loan_id": loan_id})
        assert res_exp.status_code == 200
        assert "executive_summary" in res_exp.json()

def test_scenarios_compare(client):
    res = client.get("/api/loans?page=1&limit=1")
    if res.status_code == 200 and len(res.json()["loans"]) > 0:
        loan_id = res.json()["loans"][0]["loan_id"]
        res_sc = client.post("/api/scenarios/compare", json={"loan_id": loan_id})
        assert res_sc.status_code == 200
        assert "comparison_table" in res_sc.json()
        assert len(res_sc.json()["comparison_table"]) == 4

def test_monitoring_and_audit(client):
    res_mon = client.get("/api/monitoring/drift")
    assert res_mon.status_code == 200
    assert "population_stability_index" in res_mon.json()
    
    res_aud = client.get("/api/audit")
    assert res_aud.status_code == 200
    assert isinstance(res_aud.json(), list)
''')

print("Backend tests written successfully")

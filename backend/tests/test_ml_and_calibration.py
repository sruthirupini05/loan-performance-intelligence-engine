import numpy as np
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

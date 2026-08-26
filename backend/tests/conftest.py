import pytest
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.database import init_db

@pytest.fixture(autouse=True)
def setup_database():
    init_db()

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture
def sample_raw_df():
    return pd.DataFrame({
        "loan_id": ["LN-10001", "LN-10002", "LN-10003", "LN-10001"],
        "loan_amnt": [10000.0, 25000.0, 5000.0, 10000.0],
        "int_rate": [12.5, "15.0%", 8.5, 12.5],
        "installment": [334.0, 594.0, 157.0, 334.0],
        "grade": ["B", "C", "A", "B"],
        "emp_length": ["5 years", "10+ years", "< 1 year", "5 years"],
        "annual_inc": [75000.0, "$120,000.00", np.nan, 75000.0],
        "home_ownership": ["RENT", "MORTGAGE", "OWN", "RENT"],
        "dti": [18.2, 24.5, 120.0, 18.2],
        "delinq_2yrs": [0, 1, 0, 0],
        "fico_range_low": [700, 660, 780, 700],
        "fico_range_high": [704, 664, 784, 704],
        "issue_date": ["2020-01-15", "05/20/2021", "2022-08-10", "2020-01-15"],
        "total_pymnt": [11200.0, 14000.0, 5300.0, 11200.0],
        "loan_performance": [0, 1, 0, 0]
    })

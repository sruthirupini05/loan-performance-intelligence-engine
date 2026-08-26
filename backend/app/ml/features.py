import re
import numpy as np
import pandas as pd
from typing import Tuple, List, Dict, Any
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS_NUMERIC = [
    "loan_amnt", "int_rate", "installment", "annual_inc", "dti",
    "delinq_2yrs", "fico_score", "inq_last_6mths", "open_acc",
    "pub_rec", "revol_bal", "revol_util", "total_acc",
    "loan_to_income", "installment_to_income", "emp_length_years"
]

FEATURE_COLUMNS_CATEGORICAL = [
    "grade", "home_ownership", "verification_status", "purpose", "term_months"
]

class FeatureEngineer:
    """Computes financial credit risk features and performs train-fitted transformations."""
    
    def __init__(self):
        self.medians: Dict[str, float] = {}
        self.modes: Dict[str, str] = {}
        self.scaler = StandardScaler()
        self.one_hot_columns: List[str] = []
        self.fitted_feature_names: List[str] = []
        self.is_fitted = False
        
    def _ensure_numeric_series(self, df: pd.DataFrame, col: str, default_val: float = 0.0) -> pd.Series:
        if col in df.columns:
            return pd.to_numeric(df[col], errors="coerce").fillna(default_val)
        return pd.Series(default_val, index=df.index, dtype=float)
        
    def fit_transform(self, df_input: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
        df = df_input.copy()
        
        # 1. Compute Domain-Specific Financial Indices
        if "fico_score" not in df.columns:
            low = self._ensure_numeric_series(df, "fico_range_low", 690.0)
            high = self._ensure_numeric_series(df, "fico_range_high", 694.0)
            df["fico_score"] = (low + high) / 2.0
                
        if "annual_inc" in df.columns:
            inc = self._ensure_numeric_series(df, "annual_inc", 65000.0)
            loan_amnt = self._ensure_numeric_series(df, "loan_amnt", 10000.0)
            installment = self._ensure_numeric_series(df, "installment", 300.0)
            df["loan_to_income"] = loan_amnt / (inc + 1.0)
            df["installment_to_income"] = installment / ((inc / 12.0) + 1.0)
        else:
            df["loan_to_income"] = 0.3
            df["installment_to_income"] = 0.08
            
        if "term" in df.columns:
            df["term_months"] = df["term"].apply(lambda x: 60 if "60" in str(x) else 36)
        elif "term_months" not in df.columns:
            df["term_months"] = 36
            
        if "emp_length_years" not in df.columns:
            df["emp_length_years"] = 5.0
            
        # 2. Store Imputation Medians & Modes
        for col in FEATURE_COLUMNS_NUMERIC:
            df[col] = self._ensure_numeric_series(df, col, 0.0)
            med = float(df[col].median()) if not df[col].empty else 0.0
            self.medians[col] = med
                
        for col in FEATURE_COLUMNS_CATEGORICAL:
            if col in df.columns:
                mode = str(df[col].mode().iloc[0]) if not df[col].dropna().empty else "OTHER"
                self.modes[col] = mode
                df[col] = df[col].fillna(mode).astype(str)
            else:
                self.modes[col] = "OTHER"
                df[col] = "OTHER"
                
        # 3. One-Hot Encoding
        df_encoded = pd.get_dummies(df[FEATURE_COLUMNS_CATEGORICAL], drop_first=False)
        self.one_hot_columns = list(df_encoded.columns)
        
        # 4. Combine & Scale
        X_num = df[FEATURE_COLUMNS_NUMERIC].values
        X_cat = df_encoded.values
        X_all = np.hstack([X_num, X_cat])
        
        self.scaler.fit(X_all)
        X_scaled = self.scaler.transform(X_all)
        
        self.fitted_feature_names = FEATURE_COLUMNS_NUMERIC + self.one_hot_columns
        self.is_fitted = True
        
        return X_scaled, self.fitted_feature_names
        
    def transform(self, df_input: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("FeatureEngineer must be fitted before calling transform()")
            
        df = df_input.copy()
        
        if "fico_score" not in df.columns:
            low = self._ensure_numeric_series(df, "fico_range_low", self.medians.get("fico_score", 690.0))
            high = self._ensure_numeric_series(df, "fico_range_high", self.medians.get("fico_score", 690.0) + 4.0)
            df["fico_score"] = (low + high) / 2.0
                
        if "annual_inc" in df.columns:
            inc = self._ensure_numeric_series(df, "annual_inc", self.medians.get("annual_inc", 65000.0))
            loan_amnt = self._ensure_numeric_series(df, "loan_amnt", self.medians.get("loan_amnt", 10000.0))
            installment = self._ensure_numeric_series(df, "installment", self.medians.get("installment", 300.0))
            df["loan_to_income"] = loan_amnt / (inc + 1.0)
            df["installment_to_income"] = installment / ((inc / 12.0) + 1.0)
        else:
            df["loan_to_income"] = self.medians.get("loan_to_income", 0.3)
            df["installment_to_income"] = self.medians.get("installment_to_income", 0.08)
            
        if "term" in df.columns:
            df["term_months"] = df["term"].apply(lambda x: 60 if "60" in str(x) else 36)
        elif "term_months" not in df.columns:
            df["term_months"] = 36
            
        if "emp_length_years" not in df.columns:
            df["emp_length_years"] = self.medians.get("emp_length_years", 5.0)
            
        for col in FEATURE_COLUMNS_NUMERIC:
            df[col] = self._ensure_numeric_series(df, col, self.medians.get(col, 0.0))
                
        for col in FEATURE_COLUMNS_CATEGORICAL:
            if col in df.columns:
                df[col] = df[col].fillna(self.modes.get(col, "OTHER")).astype(str)
            else:
                df[col] = self.modes.get(col, "OTHER")
                
        df_encoded = pd.get_dummies(df[FEATURE_COLUMNS_CATEGORICAL], drop_first=False)
        for col in self.one_hot_columns:
            if col not in df_encoded.columns:
                df_encoded[col] = 0
        df_encoded = df_encoded[self.one_hot_columns]
        
        X_num = df[FEATURE_COLUMNS_NUMERIC].values
        X_cat = df_encoded.values
        X_all = np.hstack([X_num, X_cat])
        
        return self.scaler.transform(X_all)

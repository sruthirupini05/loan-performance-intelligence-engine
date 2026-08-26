import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any

class TemporalSplitter:
    """Performs chronologically ordered Out-of-Time cohort partitioning to prevent temporal leakage."""
    
    def split(self, df_input: pd.DataFrame, date_col: str = "issue_date", target_col: str = "loan_performance") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
        df = df_input.copy()
        
        # Ensure parsed date
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
            df = df.sort_values(by=date_col).reset_index(drop=True)
        else:
            # Fallback index order
            df = df.reset_index(drop=True)
            
        n = len(df)
        n_train = int(n * 0.70)
        n_val = int(n * 0.15)
        
        df_train = df.iloc[:n_train].copy()
        df_val = df.iloc[n_train:n_train + n_val].copy()
        df_test = df.iloc[n_train + n_val:].copy()
        
        def format_date_range(sub_df):
            if date_col in sub_df.columns and sub_df[date_col].notna().any():
                min_d = sub_df[date_col].min().strftime("%Y-%m-%d")
                max_d = sub_df[date_col].max().strftime("%Y-%m-%d")
                return f"{min_d} to {max_d}"
            return "N/A"
            
        split_metadata = {
            "strategy": "Time-Aware Chronological Out-of-Time Split",
            "train_rows": len(df_train),
            "val_rows": len(df_val),
            "test_rows": len(df_test),
            "train_period": format_date_range(df_train),
            "val_period": format_date_range(df_val),
            "test_period": format_date_range(df_test),
            "train_default_rate": round(float(df_train[target_col].mean()), 4) if target_col in df_train.columns else 0.0,
            "val_default_rate": round(float(df_val[target_col].mean()), 4) if target_col in df_val.columns else 0.0,
            "test_default_rate": round(float(df_test[target_col].mean()), 4) if target_col in df_test.columns else 0.0
        }
        
        return df_train, df_val, df_test, split_metadata

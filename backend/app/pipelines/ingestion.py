import os
import pandas as pd
from typing import Dict, Any, List, Tuple
from backend.app.core.logging_config import logger

LEAKAGE_COLUMNS = [
    "total_pymnt", "total_pymnt_inv", "total_rec_prncp", "total_rec_int",
    "total_rec_late_fee", "recoveries", "collection_recovery_fee",
    "last_pymnt_amnt", "last_pymnt_d", "next_pymnt_d", "out_prncp", "out_prncp_inv"
]

class DataIngestionPipeline:
    """Ingests loan datasets from CSV/Parquet/JSON and detects schema & data leakage."""
    
    def ingest(self, filepath: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Dataset file not found: {filepath}")
            
        ext = os.path.splitext(filepath)[1].lower()
        if ext == ".csv":
            df = pd.read_csv(filepath, low_memory=False)
        elif ext in [".parquet", ".pq"]:
            df = pd.read_parquet(filepath)
        elif ext == ".json":
            df = pd.read_json(filepath)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
            
        logger.info(f"Ingested {len(df)} rows and {len(df.columns)} columns from {filepath}")
        
        # Schema Detection
        numeric_cols = []
        categorical_cols = []
        date_cols = []
        identifier_cols = []
        suspicious_leakage_cols = []
        
        for col in df.columns:
            col_lower = str(col).lower().strip()
            
            # Check for post-origination leakage
            if any(leak in col_lower for leak in LEAKAGE_COLUMNS):
                suspicious_leakage_cols.append(col)
                
            # Check for identifier
            if col_lower in ["loan_id", "id", "member_id"] or (df[col].nunique() / max(len(df), 1) > 0.95 and df[col].dtype == object):
                identifier_cols.append(col)
                continue
                
            # Check for date
            if "date" in col_lower or "issue_d" in col_lower or "earliest_cr" in col_lower:
                date_cols.append(col)
                continue
                
            # Check numeric vs categorical
            if pd.api.types.is_numeric_dtype(df[col]):
                numeric_cols.append(col)
            else:
                categorical_cols.append(col)
                
        schema_metadata = {
            "total_rows": len(df),
            "total_cols": len(df.columns),
            "columns": list(df.columns),
            "numeric_columns": numeric_cols,
            "categorical_columns": categorical_cols,
            "date_columns": date_cols,
            "identifier_columns": identifier_cols,
            "suspicious_leakage_columns": suspicious_leakage_cols,
            "target_candidate": "loan_performance" if "loan_performance" in df.columns else ("loan_status" if "loan_status" in df.columns else None)
        }
        
        return df, schema_metadata

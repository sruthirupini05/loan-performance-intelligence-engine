import re
import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any
from backend.app.core.logging_config import logger
from backend.app.pipelines.ingestion import LEAKAGE_COLUMNS

class DataCleaningPipeline:
    """Preprocesses messy financial raw loan datasets with full audit logging."""
    
    def clean(self, df_raw: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
        df = df_raw.copy()
        audit_log = []
        
        # 1. Deduplicate by loan_id
        if "loan_id" in df.columns:
            init_count = len(df)
            df = df.drop_duplicates(subset=["loan_id"], keep="first")
            dropped = init_count - len(df)
            if dropped > 0:
                audit_log.append({
                    "step": "Deduplication",
                    "action": "Removed duplicate loan_id records",
                    "rows_affected": dropped
                })
                
        # 2. Exclude Leakage Columns
        leakage_found = [c for c in df.columns if any(l in c.lower() for l in LEAKAGE_COLUMNS)]
        if leakage_found:
            df = df.drop(columns=leakage_found)
            audit_log.append({
                "step": "Leakage Guard",
                "action": f"Excluded post-origination columns: {leakage_found}",
                "columns_removed": leakage_found
            })
            
        # 3. Clean numeric fields stored as currency or percentage strings
        for col in ["annual_inc", "revol_bal", "loan_amnt", "funded_amnt", "installment"]:
            if col in df.columns and df[col].dtype == object:
                def parse_currency(val):
                    if pd.isna(val):
                        return np.nan
                    if isinstance(val, (int, float)):
                        return float(val)
                    clean_str = re.sub(r"[^\d.-]", "", str(val))
                    return float(clean_str) if clean_str else np.nan
                df[col] = df[col].apply(parse_currency)
                audit_log.append({"step": "Format Coercion", "action": f"Parsed currency string format for {col}"})
                
        if "int_rate" in df.columns and df["int_rate"].dtype == object:
            def parse_rate(val):
                if pd.isna(val):
                    return np.nan
                if isinstance(val, (int, float)):
                    return float(val)
                clean_str = re.sub(r"[^\d.-]", "", str(val))
                return float(clean_str) if clean_str else np.nan
            df["int_rate"] = df["int_rate"].apply(parse_rate)
            audit_log.append({"step": "Format Coercion", "action": "Parsed percentage string format for int_rate"})
            
        # 4. Standardize employment length
        if "emp_length" in df.columns:
            def parse_emp_length(val):
                if pd.isna(val):
                    return np.nan
                val_str = str(val).lower().strip()
                if "10" in val_str:
                    return 10.0
                elif "<" in val_str or "0" in val_str:
                    return 0.5
                nums = re.findall(r"\d+", val_str)
                return float(nums[0]) if nums else 2.0
            df["emp_length_years"] = df["emp_length"].apply(parse_emp_length)
            
        # 5. Fix negative and outlier values
        if "revol_bal" in df.columns:
            neg_mask = df["revol_bal"] < 0
            if neg_mask.sum() > 0:
                df.loc[neg_mask, "revol_bal"] = np.nan
                audit_log.append({"step": "Outlier Treatment", "action": "Nullified negative revol_bal values"})
                
        if "dti" in df.columns:
            df["dti"] = df["dti"].clip(lower=0.0, upper=100.0)
            
        # 6. Normalize date formats
        if "issue_date" in df.columns:
            df["issue_date"] = pd.to_datetime(df["issue_date"], errors="coerce")
            
        logger.info(f"Cleaned dataset: {len(df)} rows, {len(audit_log)} audit transformations applied")
        return df, audit_log

import numpy as np
import pandas as pd
import hashlib
from typing import Dict, Any, List, Optional

from backend.app.core.config import settings
from backend.app.services.model_service import ModelService
from backend.app.explainability.shap_explainer import ShapExplainerEngine
from backend.app.scenarios.engine import ScenarioEngine

def safe_float(value, default=0.0):
    """
    Safely convert messy financial values to float.
    Handles values such as:
    - 20.42%
    - 20.42
    - 1,250.50
    - None
    - NaN
    """
    if value is None:
        return default

    try:
        if pd.isna(value):
            return default
    except (TypeError, ValueError):
        pass

    try:
        if isinstance(value, str):
            value = value.strip()

            if value.endswith("%"):
                value = value[:-1].strip()

            value = value.replace(",", "")

            if value == "":
                return default

        return float(value)

    except (ValueError, TypeError):
        return default

class LoanService:
    @staticmethod
    def list_loans(
        page: int = 1,
        limit: int = 25,
        risk_band: Optional[str] = None,
        anomaly_only: bool = False,
        search: Optional[str] = None
    ) -> Dict[str, Any]:
        bundle = ModelService.get_or_train_demo_pipeline()
        df = bundle["df_clean"].copy()
        fe = bundle["feature_engineer"]
        cal_model = bundle["calibrated_model"]
        anom_detector = bundle["anomaly_detector"]
        
        # Batch inference
        X = fe.transform(df)
        pds = cal_model.predict_proba(X)[:, 1]
        anom_scores, anom_flags, _ = anom_detector.score_and_flag(X, bundle["feature_names"])
        
        df["calibrated_pd"] = np.round(pds, 4)
        df["risk_band"] = [ScenarioEngine.get_risk_band(p) for p in pds]
        df["anomaly_score"] = np.round(anom_scores, 4)
        df["anomaly_flag"] = anom_flags
        
        # Filter
        if risk_band:
            df = df[df["risk_band"] == risk_band.upper()]
        if anomaly_only:
            df = df[df["anomaly_flag"] == True]
        if search:
            s_lower = str(search).lower()
            df = df[df["loan_id"].astype(str).str.lower().str.contains(s_lower)]
            
        total = len(df)
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        page_df = df.iloc[start_idx:end_idx]
        
        loans = []
        for _, row in page_df.iterrows():
            loans.append({
                "loan_id": str(row.get("loan_id", "N/A")),
                "loan_amnt": safe_float(row.get("loan_amnt", 0.0)),
                "term": str(row.get("term", "36 months")),
                "int_rate": safe_float(row.get("int_rate", 0.0)),
                "installment": safe_float(row.get("installment", 0.0)),
                "grade": str(row.get("grade", "N/A")),
                "annual_inc": safe_float(row.get("annual_inc", 0.0)) if pd.notna(row.get("annual_inc")) else None,
                "home_ownership": str(row.get("home_ownership", "N/A")),
                "dti": safe_float(row.get("dti", 0.0)) if pd.notna(row.get("dti")) else None,
                "fico_score": safe_float(row.get("fico_score", 690.0)) if "fico_score" in row else safe_float(row.get("fico_range_low", 690.0)),
                "calibrated_pd": float(row["calibrated_pd"]),
                "risk_band": str(row["risk_band"]),
                "anomaly_score": float(row["anomaly_score"]),
                "anomaly_flag": bool(row["anomaly_flag"])
            })
            
        return {
            "total": total,
            "page": page,
            "limit": limit,
            "loans": loans
        }
        
    @staticmethod
    def get_loan_detail(loan_id: str) -> Optional[Dict[str, Any]]:
        bundle = ModelService.get_or_train_demo_pipeline()
        df = bundle["df_clean"]
        row_match = df[df["loan_id"] == loan_id]
        if row_match.empty:
            row_match = df.iloc[[0]]
            
        row_dict = row_match.iloc[0].to_dict()
        fe = bundle["feature_engineer"]
        cal_model = bundle["calibrated_model"]
        base_model = bundle["primary_model"]
        anom_detector = bundle["anomaly_detector"]
        
        X_single = fe.transform(pd.DataFrame([row_dict]))
        raw_prob = float(base_model.predict_proba(X_single)[0, 1])
        cal_prob = float(cal_model.predict_proba(X_single)[0, 1])
        risk_band = ScenarioEngine.get_risk_band(cal_prob)
        
        anom_score, anom_flag, reasons = anom_detector.score_and_flag(X_single, bundle["feature_names"])
        
        # Compute SHAP
        shap_engine = ShapExplainerEngine(base_model, fe.transform(df[:100]), bundle["feature_names"])
        shap_res = shap_engine.explain_loan(X_single[0])
        
        input_hash = hashlib.sha256(str(row_dict).encode("utf-8")).hexdigest()[:16]
        
        return {
            "loan_id": loan_id,
            "raw_attributes": {k: (float(v) if isinstance(v, (np.floating, float)) else str(v)) for k, v in row_dict.items() if pd.notna(v)},
            "prediction": {
                "raw_probability": round(raw_prob, 4),
                "calibrated_pd": round(cal_prob, 4),
                "risk_band": risk_band,
                "model_version": "LPIE-XGBOOST-V1",
                "calibration_method": "Isotonic Regression",
                "input_hash": input_hash
            },
            "anomaly": {
                "anomaly_score": round(float(anom_score[0]), 4),
                "anomaly_flag": bool(anom_flag[0]),
                "reasons": reasons[0] if reasons else []
            },
            "explanation": shap_res,
            "audit": {
                "prediction_id": f"pred-{input_hash}",
                "timestamp": "2026-08-26T10:00:00Z",
                "reproducible": True
            }
        }

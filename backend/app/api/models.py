from fastapi import APIRouter
from backend.app.services.model_service import ModelService

router = APIRouter(prefix="/models", tags=["Models"])

@router.get("")
def list_models():
    bundle = ModelService.get_or_train_demo_pipeline()
    models_summary = []
    for name, m_info in bundle["models"].items():
        models_summary.append({
            "model_name": name,
            "metrics": m_info["metrics"],
            "top_features": m_info["top_features"]
        })
    return {
        "active_model": "XGBoost",
        "models": models_summary,
        "temporal_split": bundle["split_meta"]
    }

@router.get("/metrics")
def get_active_model_metrics():
    bundle = ModelService.get_or_train_demo_pipeline()
    xgb_info = bundle["models"]["XGBoost"]
    return {
        "model_name": "XGBoost",
        "metrics": xgb_info["metrics"],
        "calibration": xgb_info["calibration_details"],
        "top_features": xgb_info["top_features"],
        "temporal_split": bundle["split_meta"]
    }

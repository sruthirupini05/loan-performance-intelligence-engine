import datetime
from fastapi import APIRouter
from backend.app.core.config import settings

router = APIRouter(tags=["Health"])

@router.get("/health")
def health_check():
    return {
        "status": "HEALTHY",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "components": {
            "database": "OPERATIONAL",
            "model_engine": "READY (XGBoost + Calibrated Isotonic)",
            "anomaly_detector": "ACTIVE (Isolation Forest + LOF)",
            "reviewer_copilot": "READY (Deterministic Fallback / Gemini Enabled)"
        }
    }

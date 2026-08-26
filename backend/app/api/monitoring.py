from fastapi import APIRouter
from backend.app.services.monitoring_service import MonitoringService

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])

@router.get("/drift")
def get_feature_drift_report():
    return MonitoringService.generate_drift_report()

import datetime
from fastapi import APIRouter
from backend.app.services.loan_service import LoanService

router = APIRouter(prefix="/audit", tags=["Audit Trail"])

@router.get("")
def list_audit_trail():
    loans_res = LoanService.list_loans(page=1, limit=50)
    audit_records = []
    for l in loans_res["loans"]:
        audit_records.append({
            "prediction_id": f"pred-sha256-{l['loan_id']}",
            "loan_id": l["loan_id"],
            "timestamp": "2026-08-26T10:15:00Z",
            "model_version": "LPIE-XGBOOST-V1",
            "feature_version": "v1.0-standardized",
            "calibrated_pd": l["calibrated_pd"],
            "risk_band": l["risk_band"],
            "anomaly_score": l["anomaly_score"],
            "audit_hash": f"0x{abs(hash(l['loan_id'])) % 0xFFFFFFFF:08x}"
        })
    return audit_records

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.app.services.loan_service import LoanService
from backend.app.reviewer.copilot import ReviewerCopilot

router = APIRouter(prefix="/reviewer", tags=["Reviewer Copilot"])

class ExplainRequest(BaseModel):
    loan_id: str

class ChatRequest(BaseModel):
    loan_id: str
    message: str

@router.post("/explain")
def get_reviewer_explanation(req: ExplainRequest):
    detail = LoanService.get_loan_detail(req.loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {req.loan_id} not found")
        
    evidence = {
        "loan_id": req.loan_id,
        "calibrated_pd": detail["prediction"]["calibrated_pd"],
        "risk_band": detail["prediction"]["risk_band"],
        "anomaly_score": detail["anomaly"]["anomaly_score"],
        "anomaly_flag": detail["anomaly"]["anomaly_flag"],
        "top_risk_factors": detail["explanation"]["top_positive_risk_factors"],
        "protective_factors": detail["explanation"]["top_protective_factors"]
    }
    
    copilot = ReviewerCopilot()
    return copilot.generate_review(evidence)

@router.post("/chat")
def chat_with_reviewer(req: ChatRequest):
    detail = LoanService.get_loan_detail(req.loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {req.loan_id} not found")
        
    evidence = {
        "loan_id": req.loan_id,
        "calibrated_pd": detail["prediction"]["calibrated_pd"],
        "risk_band": detail["prediction"]["risk_band"],
        "anomaly_score": detail["anomaly"]["anomaly_score"],
        "top_risk_factors": detail["explanation"]["top_positive_risk_factors"]
    }
    
    copilot = ReviewerCopilot()
    resp_text = copilot.chat(req.loan_id, req.message, evidence)
    return {
        "loan_id": req.loan_id,
        "response": resp_text,
        "grounded_evidence_used": ["Calibrated PD", "Risk Band", "SHAP Factors", "Isotonic Calibration"],
        "is_llm_generated": False
    }

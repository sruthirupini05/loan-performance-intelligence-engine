from typing import Optional
from fastapi import APIRouter, Query, HTTPException
from backend.app.services.loan_service import LoanService

router = APIRouter(prefix="/loans", tags=["Loans"])

@router.get("")
def list_loans(
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    risk_band: Optional[str] = None,
    anomaly_only: bool = False,
    search: Optional[str] = None
):
    return LoanService.list_loans(
        page=page,
        limit=limit,
        risk_band=risk_band,
        anomaly_only=anomaly_only,
        search=search
    )

@router.get("/{loan_id}")
def get_loan(loan_id: str):
    detail = LoanService.get_loan_detail(loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {loan_id} not found")
    return detail

@router.get("/{loan_id}/explanation")
def get_loan_explanation(loan_id: str):
    detail = LoanService.get_loan_detail(loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {loan_id} not found")
    return detail["explanation"]

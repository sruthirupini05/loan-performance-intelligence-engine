from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class LoanRecord(BaseModel):
    loan_id: str
    loan_amnt: float
    term: str
    int_rate: float
    installment: float
    grade: str
    sub_grade: Optional[str] = None
    emp_length: Optional[str] = None
    home_ownership: str
    annual_inc: Optional[float] = None
    verification_status: Optional[str] = None
    issue_date: Optional[str] = None
    loan_status: Optional[str] = None
    purpose: Optional[str] = None
    dti: Optional[float] = None
    delinq_2yrs: Optional[int] = 0
    fico_score: Optional[float] = None
    revol_util: Optional[float] = None
    addr_state: Optional[str] = None
    
    # Inferred Risk fields
    calibrated_pd: Optional[float] = None
    risk_band: Optional[str] = None
    anomaly_score: Optional[float] = None
    anomaly_flag: Optional[bool] = False

class LoanListResponse(BaseModel):
    total: int
    page: int
    limit: int
    loans: List[Dict[str, Any]]

class LoanDetailResponse(BaseModel):
    loan_id: str
    raw_attributes: Dict[str, Any]
    engineered_features: Dict[str, Any]
    prediction: Dict[str, Any]
    explanation: Dict[str, Any]
    anomaly: Dict[str, Any]
    audit: Dict[str, Any]

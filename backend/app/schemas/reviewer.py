from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class ReviewerExplanationResponse(BaseModel):
    loan_id: str
    calibrated_pd: float
    risk_band: str
    anomaly_score: float
    anomaly_flag: bool
    executive_summary: str
    risk_drivers_explanation: str
    protective_factors_explanation: str
    reviewer_underwriting_questions: List[str]
    recommended_actions: List[str]
    is_llm_generated: bool
    llm_model: str
    evidence_grounding: Dict[str, Any]

class ChatMessage(BaseModel):
    role: str  # user, assistant, system
    content: str

class ChatRequest(BaseModel):
    loan_id: str
    message: str
    history: Optional[List[ChatMessage]] = None

class ChatResponse(BaseModel):
    loan_id: str
    response: str
    grounded_evidence_used: List[str]
    is_llm_generated: bool

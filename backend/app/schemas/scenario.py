from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class ScenarioRequest(BaseModel):
    loan_id: str
    delta_income_pct: float = 0.0      # e.g. -10.0 for -10%
    delta_int_rate_bps: float = 0.0    # e.g. +200.0 for +2%
    delta_dti_pct: float = 0.0         # e.g. +5.0
    delta_employment_years: float = 0.0
    custom_overrides: Optional[Dict[str, Any]] = None

class ScenarioResult(BaseModel):
    loan_id: str
    scenario_name: str
    base_pd: float
    scenario_pd: float
    delta_pd: float
    base_risk_band: str
    scenario_risk_band: str
    risk_band_transition: str
    modified_features: Dict[str, Any]

class MultiScenarioCompareRequest(BaseModel):
    loan_id: str
    scenarios: Optional[List[Dict[str, Any]]] = None

class MultiScenarioCompareResponse(BaseModel):
    loan_id: str
    base_pd: float
    base_risk_band: str
    comparison_table: List[ScenarioResult]

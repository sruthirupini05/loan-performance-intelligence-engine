from typing import List, Dict, Any
from pydantic import BaseModel

class DriftAlert(BaseModel):
    feature: str
    psi_value: float
    severity: str  # STABLE (<0.10), MODERATE (0.10-0.25), SIGNIFICANT (>0.25)
    baseline_mean: float
    current_mean: float
    message: str

class MonitoringReport(BaseModel):
    total_features_monitored: int
    alerts: List[DriftAlert]
    overall_drift_status: str
    population_stability_index: Dict[str, float]
    prediction_drift: Dict[str, Any]

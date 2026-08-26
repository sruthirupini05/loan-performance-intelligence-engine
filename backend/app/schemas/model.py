from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class ModelMetrics(BaseModel):
    model_name: str
    algorithm: str
    roc_auc: float
    pr_auc: float
    precision: float
    recall: float
    f1_score: float
    accuracy: float
    brier_score_raw: float
    brier_score_calibrated: float
    log_loss: float
    expected_calibration_error: float
    confusion_matrix: Dict[str, int]
    training_period: str
    validation_period: str
    test_period: str

class ModelRegistryResponse(BaseModel):
    models: List[Dict[str, Any]]
    active_model_id: str
    calibration_comparison: Dict[str, Any]
    feature_importance: List[Dict[str, Any]]

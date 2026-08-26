from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class DataQualityAlert(BaseModel):
    severity: str  # CRITICAL, WARNING, INFO
    column: str
    affected_rows: int
    affected_percentage: float
    reason: str
    recommended_action: str

class DataQualityScore(BaseModel):
    overall_score: float
    completeness: float
    validity: float
    consistency: float
    uniqueness: float
    temporal_integrity: float
    calculation_breakdown: str

class ColumnStats(BaseModel):
    name: str
    dtype: str
    missing_count: int
    missing_percentage: float
    unique_count: int
    sample_values: List[Any]
    is_numeric: bool
    is_date: bool
    is_suspicious_leakage: bool = False
    mean: Optional[float] = None
    std: Optional[float] = None
    min: Optional[float] = None
    max: Optional[float] = None
    skewness: Optional[float] = None

class DatasetProfile(BaseModel):
    dataset_id: str
    dataset_name: str
    row_count: int
    column_count: int
    duplicate_rows: int
    duplicate_loan_ids: int
    data_quality_score: DataQualityScore
    alerts: List[DataQualityAlert]
    column_profiles: List[ColumnStats]
    target_distribution: Dict[str, Any]
    correlation_pairs: List[Dict[str, Any]]

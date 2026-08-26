import os

# backend/app/models/orm.py
with open("backend/app/models/orm.py", "w", encoding="utf-8") as f:
    f.write('''import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, JSON
from backend.app.core.database import Base

class DatasetORM(Base):
    __tablename__ = "datasets"
    id = Column(String(64), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    filepath = Column(String(1024), nullable=False)
    file_type = Column(String(32), default="csv")
    row_count = Column(Integer, default=0)
    col_count = Column(Integer, default=0)
    quality_score = Column(Float, default=0.0)
    profile_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class JobORM(Base):
    __tablename__ = "jobs"
    id = Column(String(64), primary_key=True, index=True)
    type = Column(String(64), nullable=False)
    status = Column(String(32), default="QUEUED")  # QUEUED, RUNNING, COMPLETED, FAILED
    progress = Column(Float, default=0.0)
    current_stage = Column(String(255), default="Initializing")
    dataset_id = Column(String(64), nullable=True)
    result_json = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class ModelRegistryORM(Base):
    __tablename__ = "model_registry"
    id = Column(String(64), primary_key=True, index=True)
    model_id = Column(String(64), unique=True, index=True)
    version = Column(String(32), default="1.0.0")
    algorithm = Column(String(64), nullable=False)
    training_date = Column(DateTime, default=datetime.datetime.utcnow)
    metrics_json = Column(JSON, nullable=True)
    calibration_method = Column(String(64), default="isotonic")
    feature_version = Column(String(32), default="v1.0")
    artifact_path = Column(String(1024), nullable=True)
    is_active = Column(Boolean, default=True)

class PredictionORM(Base):
    __tablename__ = "predictions"
    id = Column(String(64), primary_key=True, index=True)
    loan_id = Column(String(64), index=True)
    dataset_id = Column(String(64), index=True)
    model_id = Column(String(64), index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    input_hash = Column(String(64), nullable=True)
    raw_probability = Column(Float, nullable=False)
    calibrated_probability = Column(Float, nullable=False)
    risk_band = Column(String(32), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    anomaly_score = Column(Float, default=0.0)
    anomaly_flag = Column(Boolean, default=False)
    shap_values_json = Column(JSON, nullable=True)
    features_json = Column(JSON, nullable=True)

class AuditRecordORM(Base):
    __tablename__ = "audit_records"
    id = Column(String(64), primary_key=True, index=True)
    prediction_id = Column(String(64), index=True)
    loan_id = Column(String(64), index=True)
    model_version = Column(String(32), nullable=False)
    feature_version = Column(String(32), nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    input_hash = Column(String(64), nullable=False)
    decision_summary = Column(Text, nullable=True)
    reviewer_notes = Column(Text, nullable=True)
    scenario_id = Column(String(64), nullable=True)
''')

# backend/app/schemas/dataset.py
with open("backend/app/schemas/dataset.py", "w", encoding="utf-8") as f:
    f.write('''from typing import List, Dict, Any, Optional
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
''')

# backend/app/schemas/loan.py
with open("backend/app/schemas/loan.py", "w", encoding="utf-8") as f:
    f.write('''from typing import List, Dict, Any, Optional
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
''')

# backend/app/schemas/scenario.py
with open("backend/app/schemas/scenario.py", "w", encoding="utf-8") as f:
    f.write('''from typing import List, Dict, Any, Optional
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
''')

# backend/app/schemas/reviewer.py
with open("backend/app/schemas/reviewer.py", "w", encoding="utf-8") as f:
    f.write('''from typing import List, Dict, Any, Optional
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
''')

# backend/app/schemas/model.py
with open("backend/app/schemas/model.py", "w", encoding="utf-8") as f:
    f.write('''from typing import List, Dict, Any, Optional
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
''')

# backend/app/schemas/monitoring.py
with open("backend/app/schemas/monitoring.py", "w", encoding="utf-8") as f:
    f.write('''from typing import List, Dict, Any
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
''')

print("ORM models and Pydantic schemas created successfully")

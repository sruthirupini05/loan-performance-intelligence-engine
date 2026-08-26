import datetime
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

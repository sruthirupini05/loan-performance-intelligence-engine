import uuid
import datetime
from typing import Dict, Any, Optional
from backend.app.core.database import SessionLocal
from backend.app.models.orm import JobORM
from backend.app.services.model_service import ModelService

class JobService:
    @staticmethod
    def create_job(job_type: str, dataset_id: str = None) -> JobORM:
        db = SessionLocal()
        try:
            job_id = f"job-{uuid.uuid4().hex[:8]}"
            job = JobORM(
                id=job_id,
                type=job_type,
                status="QUEUED",
                progress=0.0,
                current_stage="Queued in task worker pool",
                dataset_id=dataset_id
            )
            db.add(job)
            db.commit()
            db.refresh(job)
            return job
        finally:
            db.close()
            
    @staticmethod
    def get_job(job_id: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            j = db.query(JobORM).filter(JobORM.id == job_id).first()
            if not j:
                return None
            return {
                "id": j.id,
                "type": j.type,
                "status": j.status,
                "progress": j.progress,
                "current_stage": j.current_stage,
                "dataset_id": j.dataset_id,
                "result": j.result_json,
                "error": j.error,
                "created_at": j.created_at.isoformat() if j.created_at else None,
                "updated_at": j.updated_at.isoformat() if j.updated_at else None
            }
        finally:
            db.close()
            
    @staticmethod
    def execute_demo_pipeline_job(job_id: str):
        db = SessionLocal()
        try:
            j = db.query(JobORM).filter(JobORM.id == job_id).first()
            if not j:
                return
            j.status = "RUNNING"
            j.progress = 20.0
            j.current_stage = "Data Ingestion & Schema Profiling"
            db.commit()
            
            # Step 1: Train & Calibrate
            bundle = ModelService.get_or_train_demo_pipeline()
            
            j.progress = 60.0
            j.current_stage = "Probability Calibration & Anomaly Fit"
            db.commit()
            
            j.progress = 100.0
            j.status = "COMPLETED"
            j.current_stage = "Intelligence Engine Ready"
            j.result_json = {
                "active_model": "LPIE-XGBOOST-V1",
                "calibration": "Isotonic Regression",
                "models_compared": list(bundle["models"].keys()),
                "total_loans_evaluated": len(bundle["df_clean"])
            }
            db.commit()
        except Exception as e:
            j = db.query(JobORM).filter(JobORM.id == job_id).first()
            if j:
                j.status = "FAILED"
                j.error = str(e)
                db.commit()
        finally:
            db.close()

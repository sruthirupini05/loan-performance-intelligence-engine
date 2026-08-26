import os
import uuid
import pandas as pd
from typing import List, Dict, Any, Optional
from backend.app.core.config import settings
from backend.app.core.database import SessionLocal
from backend.app.models.orm import DatasetORM
from backend.app.pipelines.ingestion import DataIngestionPipeline
from backend.app.pipelines.profiling import DataProfiler

class DatasetService:
    @staticmethod
    def list_datasets() -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            items = db.query(DatasetORM).all()
            return [
                {
                    "id": item.id,
                    "name": item.name,
                    "filepath": item.filepath,
                    "row_count": item.row_count,
                    "col_count": item.col_count,
                    "quality_score": item.quality_score,
                    "created_at": item.created_at.isoformat() if item.created_at else None
                }
                for item in items
            ]
        finally:
            db.close()
            
    @staticmethod
    def get_dataset_profile(dataset_id: str) -> Optional[Dict[str, Any]]:
        db = SessionLocal()
        try:
            ds = db.query(DatasetORM).filter(DatasetORM.id == dataset_id).first()
            if not ds:
                return None
            if ds.profile_json:
                return ds.profile_json
                
            # Compute profile if not cached
            ingestor = DataIngestionPipeline()
            df, meta = ingestor.ingest(ds.filepath)
            profiler = DataProfiler()
            prof = profiler.profile(df, dataset_id=ds.id, dataset_name=ds.name)
            prof_dict = prof.dict()
            
            ds.profile_json = prof_dict
            ds.quality_score = prof.data_quality_score.overall_score
            ds.row_count = prof.row_count
            ds.col_count = prof.column_count
            db.commit()
            return prof_dict
        finally:
            db.close()
            
    @staticmethod
    def register_dataset(name: str, filepath: str) -> DatasetORM:
        db = SessionLocal()
        try:
            ds_id = f"ds-{uuid.uuid4().hex[:8]}"
            ingestor = DataIngestionPipeline()
            df, meta = ingestor.ingest(filepath)
            profiler = DataProfiler()
            prof = profiler.profile(df, dataset_id=ds_id, dataset_name=name)
            
            ds = DatasetORM(
                id=ds_id,
                name=name,
                filepath=filepath,
                file_type="csv",
                row_count=len(df),
                col_count=len(df.columns),
                quality_score=prof.data_quality_score.overall_score,
                profile_json=prof.dict()
            )
            db.add(ds)
            db.commit()
            db.refresh(ds)
            return ds
        finally:
            db.close()

import os
import joblib
from typing import Dict, Any, Optional
from backend.app.core.config import settings
from backend.app.core.database import SessionLocal
from backend.app.models.orm import ModelRegistryORM
from backend.app.ml.features import FeatureEngineer
from backend.app.ml.trainer import ModelTrainer
from backend.app.ml.temporal_split import TemporalSplitter
from backend.app.anomaly.detector import AnomalyDetector
from backend.app.pipelines.cleaning import DataCleaningPipeline
from backend.app.pipelines.ingestion import DataIngestionPipeline

# In-memory artifact cache
_CACHED_MODELS = {}

class ModelService:
    @staticmethod
    def get_or_train_demo_pipeline(dataset_filepath: str = None) -> Dict[str, Any]:
        global _CACHED_MODELS
        if "trained_pipeline" in _CACHED_MODELS:
            return _CACHED_MODELS["trained_pipeline"]
            
        fp = dataset_filepath or settings.DEMO_DATA_PATH
        ingestor = DataIngestionPipeline()
        df_raw, meta = ingestor.ingest(fp)
        
        cleaner = DataCleaningPipeline()
        df_clean, clean_audit = cleaner.clean(df_raw)
        
        splitter = TemporalSplitter()
        df_train, df_val, df_test, split_meta = splitter.split(df_clean)
        
        target_col = "loan_performance"
        y_train = df_train[target_col].values.astype(int)
        y_val = df_val[target_col].values.astype(int)
        y_test = df_test[target_col].values.astype(int)
        
        fe = FeatureEngineer()
        X_train, feature_names = fe.fit_transform(df_train)
        X_val = fe.transform(df_val)
        X_test = fe.transform(df_test)
        
        trainer = ModelTrainer()
        model_results = trainer.train_all_models(X_train, y_train, X_val, y_val, X_test, y_test, feature_names)
        
        # Primary model: XGBoost
        primary_bundle = model_results["XGBoost"]
        
        # Anomaly Detector
        anomaly_det = AnomalyDetector(contamination=settings.ANOMALY_CONTAMINATION)
        anomaly_det.fit(X_train)
        
        # Persist registry entry in DB
        db = SessionLocal()
        try:
            reg = db.query(ModelRegistryORM).filter(ModelRegistryORM.model_id == "LPIE-XGBOOST-V1").first()
            if not reg:
                reg = ModelRegistryORM(
                    id="reg-xgb-01",
                    model_id="LPIE-XGBOOST-V1",
                    version="1.0.0",
                    algorithm="XGBoost Gradient Boosted Trees",
                    metrics_json=primary_bundle["metrics"],
                    calibration_method="Isotonic Regression",
                    feature_version="v1.0-standardized",
                    is_active=True
                )
                db.add(reg)
                db.commit()
        finally:
            db.close()
            
        pipeline_bundle = {
            "feature_engineer": fe,
            "feature_names": feature_names,
            "models": model_results,
            "primary_model": primary_bundle["base_model"],
            "calibrated_model": primary_bundle["calibrated_model"],
            "anomaly_detector": anomaly_det,
            "df_clean": df_clean,
            "split_meta": split_meta
        }
        
        _CACHED_MODELS["trained_pipeline"] = pipeline_bundle
        return pipeline_bundle

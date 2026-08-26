import numpy as np
from typing import Dict, Any, List, Tuple
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (
    roc_auc_score, average_precision_score, precision_score,
    recall_score, f1_score, accuracy_score, confusion_matrix, log_loss
)
from backend.app.ml.calibration import ModelCalibrator

class ModelTrainer:
    """Trains, compares, and calibrates Logistic Regression, Random Forest, and XGBoost models."""
    
    def train_all_models(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
        feature_names: List[str]
    ) -> Dict[str, Any]:
        
        # 1. Logistic Regression Baseline
        lr_model = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
        lr_model.fit(X_train, y_train)
        
        # 2. Random Forest Non-linear Baseline
        rf_model = RandomForestClassifier(n_estimators=100, max_depth=10, class_weight="balanced", random_state=42, n_jobs=-1)
        rf_model.fit(X_train, y_train)
        
        # 3. XGBoost High-Performance Primary Engine
        pos_weight = float(np.sum(y_train == 0) / max(np.sum(y_train == 1), 1))
        xgb_model = XGBClassifier(
            n_estimators=150,
            max_depth=5,
            learning_rate=0.08,
            scale_pos_weight=pos_weight,
            eval_metric="aucpr",
            random_state=42,
            n_jobs=-1
        )
        xgb_model.fit(X_train, y_train)
        
        # Calibrate All Models on Validation Set
        models = {
            "Logistic Regression": (lr_model, ModelCalibrator("sigmoid").fit(lr_model, X_val, y_val)),
            "Random Forest": (rf_model, ModelCalibrator("isotonic").fit(rf_model, X_val, y_val)),
            "XGBoost": (xgb_model, ModelCalibrator("isotonic").fit(xgb_model, X_val, y_val))
        }
        
        results = {}
        for name, (base_m, cal_m) in models.items():
            # Test Set Inference
            raw_probs_test = base_m.predict_proba(X_test)[:, 1]
            cal_probs_test = cal_m.predict_proba(X_test)[:, 1]
            preds_test = (cal_probs_test >= 0.5).astype(int)
            
            roc_auc = float(roc_auc_score(y_test, cal_probs_test))
            pr_auc = float(average_precision_score(y_test, cal_probs_test))
            prec = float(precision_score(y_test, preds_test, zero_division=0))
            rec = float(recall_score(y_test, preds_test, zero_division=0))
            f1 = float(f1_score(y_test, preds_test, zero_division=0))
            acc = float(accuracy_score(y_test, preds_test))
            loss = float(log_loss(y_test, cal_probs_test))
            
            cm = confusion_matrix(y_test, preds_test)
            cm_dict = {
                "true_negative": int(cm[0, 0]),
                "false_positive": int(cm[0, 1]),
                "false_negative": int(cm[1, 0]),
                "true_positive": int(cm[1, 1])
            }
            
            calib_eval = ModelCalibrator.evaluate_calibration(y_test, raw_probs_test, cal_probs_test)
            
            # Feature Importance
            if hasattr(base_m, "feature_importances_"):
                importances = base_m.feature_importances_
            elif hasattr(base_m, "coef_"):
                importances = np.abs(base_m.coef_[0])
            else:
                importances = np.zeros(len(feature_names))
                
            top_feats = []
            for idx in np.argsort(importances)[::-1][:10]:
                top_feats.append({
                    "feature": feature_names[idx] if idx < len(feature_names) else f"feature_{idx}",
                    "importance": round(float(importances[idx]), 4)
                })
                
            results[name] = {
                "base_model": base_m,
                "calibrated_model": cal_m,
                "metrics": {
                    "model_name": name,
                    "roc_auc": round(roc_auc, 4),
                    "pr_auc": round(pr_auc, 4),
                    "precision": round(prec, 4),
                    "recall": round(rec, 4),
                    "f1_score": round(f1, 4),
                    "accuracy": round(acc, 4),
                    "log_loss": round(loss, 4),
                    "brier_score_raw": calib_eval["brier_score_raw"],
                    "brier_score_calibrated": calib_eval["brier_score_calibrated"],
                    "expected_calibration_error": calib_eval["expected_calibration_error"],
                    "confusion_matrix": cm_dict
                },
                "calibration_details": calib_eval,
                "top_features": top_feats
            }
            
        return results

import numpy as np
from typing import Dict, Any, List, Tuple
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import brier_score_loss

class ModelCalibrator:
    """Calibrates model output probabilities via Platt Scaling and Isotonic Regression."""
    
    def __init__(self, method: str = "isotonic"):
        self.method = method  # "isotonic" or "sigmoid"
        self.calibrator = None
        
    def fit(self, base_model, X_val: np.ndarray, y_val: np.ndarray):
        # We wrap the pre-fitted base_model using cv="prefit"
        self.calibrator = CalibratedClassifierCV(estimator=base_model, method=self.method, cv="prefit")
        self.calibrator.fit(X_val, y_val)
        return self
        
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.calibrator is None:
            raise RuntimeError("Calibrator is not fitted.")
        return self.calibrator.predict_proba(X)
        
    @staticmethod
    def evaluate_calibration(y_true: np.ndarray, raw_probs: np.ndarray, cal_probs: np.ndarray) -> Dict[str, Any]:
        brier_raw = float(brier_score_loss(y_true, raw_probs))
        brier_cal = float(brier_score_loss(y_true, cal_probs))
        
        # 10-bin Reliability Curve
        prob_true_raw, prob_pred_raw = calibration_curve(y_true, raw_probs, n_bins=10, strategy="uniform")
        prob_true_cal, prob_pred_cal = calibration_curve(y_true, cal_probs, n_bins=10, strategy="uniform")
        
        # Expected Calibration Error (ECE)
        ece_cal = float(np.mean(np.abs(prob_true_cal - prob_pred_cal))) if len(prob_true_cal) > 0 else 0.0
        
        curve_data = []
        for i in range(len(prob_pred_cal)):
            curve_data.append({
                "bin": i + 1,
                "predicted_pd": round(float(prob_pred_cal[i]), 3),
                "empirical_default_rate": round(float(prob_true_cal[i]), 3)
            })
            
        return {
            "brier_score_raw": round(brier_raw, 4),
            "brier_score_calibrated": round(brier_cal, 4),
            "brier_score_reduction_pct": round(((brier_raw - brier_cal) / max(brier_raw, 1e-6)) * 100.0, 2),
            "expected_calibration_error": round(ece_cal, 4),
            "reliability_curve": curve_data
        }

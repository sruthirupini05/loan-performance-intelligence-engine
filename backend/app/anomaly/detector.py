import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor

class AnomalyDetector:
    """Ensembles Isolation Forest and LOF to isolate unusual loan structuring vs pure credit risk."""
    
    def __init__(self, contamination: float = 0.05):
        self.contamination = contamination
        self.iso_forest = IsolationForest(contamination=contamination, random_state=42, n_jobs=-1)
        self.lof = LocalOutlierFactor(n_neighbors=20, contamination=contamination, novelty=True, n_jobs=-1)
        self.is_fitted = False
        
    def fit(self, X_train: np.ndarray):
        self.iso_forest.fit(X_train)
        self.lof.fit(X_train)
        self.is_fitted = True
        return self
        
    def score_and_flag(self, X: np.ndarray, feature_names: List[str] = None) -> Tuple[np.ndarray, np.ndarray, List[List[str]]]:
        if not self.is_fitted:
            raise RuntimeError("AnomalyDetector is not fitted.")
            
        # Isolation forest scores: negative anomaly score (lower is more anomalous)
        iso_scores = -self.iso_forest.score_samples(X)  # Higher is more anomalous
        iso_min, iso_max = iso_scores.min(), iso_scores.max()
        iso_norm = (iso_scores - iso_min) / max((iso_max - iso_min), 1e-6)
        
        # LOF scores
        lof_scores = -self.lof.score_samples(X)
        lof_min, lof_max = lof_scores.min(), lof_scores.max()
        lof_norm = (lof_scores - lof_min) / max((lof_max - lof_min), 1e-6)
        
        # Composite score
        composite_scores = (iso_norm * 0.6) + (lof_norm * 0.4)
        flags = composite_scores >= np.percentile(composite_scores, 100 * (1 - self.contamination))
        
        reasons_all = []
        for i in range(len(X)):
            if flags[i]:
                # Identify extreme feature deviations in standardized space
                deviations = np.abs(X[i])
                top_dev_indices = np.argsort(deviations)[::-1][:3]
                reasons = []
                for idx in top_dev_indices:
                    f_name = feature_names[idx] if (feature_names and idx < len(feature_names)) else f"feature_{idx}"
                    reasons.append(f"Extreme statistical deviation in {f_name} (Z-score: {deviations[idx]:.1f})")
                reasons_all.append(reasons)
            else:
                reasons_all.append([])
                
        return composite_scores, flags, reasons_all

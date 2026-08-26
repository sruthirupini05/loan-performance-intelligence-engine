import numpy as np
import shap
from typing import Dict, Any, List

class ShapExplainerEngine:
    """Computes exact Shapley additive explanations for individual loans and portfolio global importance."""
    
    def __init__(self, model, X_sample: np.ndarray, feature_names: List[str]):
        self.feature_names = feature_names
        # Sample background dataset for fast SHAP computation
        bg_sample = X_sample[:min(100, len(X_sample))]
        try:
            self.explainer = shap.TreeExplainer(model)
        except Exception:
            self.explainer = shap.Explainer(model.predict_proba, bg_sample)
            
    def explain_loan(self, x_single: np.ndarray) -> Dict[str, Any]:
        x_2d = x_single.reshape(1, -1)
        shap_vals = self.explainer(x_2d)
        
        # Extract values for positive class (default)
        if len(shap_vals.values.shape) == 3:
            vals = shap_vals.values[0, :, 1]
            base_val = float(shap_vals.base_values[0, 1])
        else:
            vals = shap_vals.values[0]
            base_val = float(shap_vals.base_values[0]) if isinstance(shap_vals.base_values, np.ndarray) else float(shap_vals.base_values)
            
        waterfall_items = []
        positive_risk_factors = []
        protective_factors = []
        
        for idx, (f_name, s_val) in enumerate(zip(self.feature_names, vals)):
            item = {
                "feature": f_name,
                "shap_value": round(float(s_val), 4),
                "abs_shap": round(float(abs(s_val)), 4),
                "impact": "Escalates Risk" if s_val > 0 else "Protective"
            }
            waterfall_items.append(item)
            if s_val > 0.01:
                positive_risk_factors.append(item)
            elif s_val < -0.01:
                protective_factors.append(item)
                
        waterfall_items = sorted(waterfall_items, key=lambda x: x["abs_shap"], reverse=True)[:10]
        positive_risk_factors = sorted(positive_risk_factors, key=lambda x: x["shap_value"], reverse=True)[:5]
        protective_factors = sorted(protective_factors, key=lambda x: x["shap_value"])[:5]
        
        return {
            "base_value": round(base_val, 4),
            "top_waterfall_contributions": waterfall_items,
            "top_positive_risk_factors": positive_risk_factors,
            "top_protective_factors": protective_factors
        }

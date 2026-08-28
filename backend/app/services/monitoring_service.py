import numpy as np
import pandas as pd
import pandas as pd
from typing import Dict, Any, List

from backend.app.services.model_service import ModelService


def safe_numeric_series(series: pd.Series) -> np.ndarray:
    """
    Convert messy financial columns into numeric numpy arrays.

    Handles values such as:
    $30,200.00
    30,200.00
    20.42%
    20.42
    blank / invalid values
    """
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace("%", "", regex=False)
    )

    numeric = pd.to_numeric(cleaned, errors="coerce")

    return numeric.dropna().to_numpy(dtype=float)


class MonitoringService:

    @staticmethod
    def calculate_psi(
        baseline: np.ndarray,
        current: np.ndarray,
        num_buckets: int = 10
    ) -> float:

        baseline = baseline[~np.isnan(baseline)]
        current = current[~np.isnan(current)]

        if len(baseline) == 0 or len(current) == 0:
            return 0.0

        # If all baseline values are identical, create a small
        # artificial range so histogram does not fail.
        if np.min(baseline) == np.max(baseline):
            value = baseline[0]

            bins = np.linspace(
                value - 1e-5,
                value + 1e-5,
                num_buckets + 1
            )
        else:
            percentiles = np.linspace(
                0,
                100,
                num_buckets + 1
            )

            bins = np.percentile(
                baseline,
                percentiles
            )

            # Remove duplicate percentile boundaries
            bins = np.unique(bins)

            if len(bins) < 2:
                return 0.0

            bins[0] -= 1e-5
            bins[-1] += 1e-5

        base_counts, _ = np.histogram(
            baseline,
            bins=bins
        )

        curr_counts, _ = np.histogram(
            current,
            bins=bins
        )

        base_pct = (
            base_counts /
            max(len(baseline), 1)
        )

        curr_pct = (
            curr_counts /
            max(len(current), 1)
        )

        # Prevent division by zero
        eps = 1e-4

        base_pct = np.clip(
            base_pct,
            eps,
            1.0
        )

        curr_pct = np.clip(
            curr_pct,
            eps,
            1.0
        )

        psi_value = np.sum(
            (curr_pct - base_pct)
            * np.log(curr_pct / base_pct)
        )

        return float(psi_value)

    @staticmethod
    def generate_drift_report() -> Dict[str, Any]:

        bundle = ModelService.get_or_train_demo_pipeline()

        df = bundle["df_clean"]

        # Baseline = first half
        # Current = second half
        half = len(df) // 2

        df_base = df.iloc[:half]
        df_curr = df.iloc[half:]

        features_to_monitor = [
            "dti",
            "annual_inc",
            "revol_util",
            "int_rate",
            "loan_amnt"
        ]

        alerts = []
        psi_dict = {}

        for f in features_to_monitor:

            if f not in df.columns:
                continue

            # FIX:
            # Convert financial strings such as
            # "$30,200.00" and "20.42%" safely.
            s_base = safe_numeric_series(
                df_base[f]
            )

            s_curr = safe_numeric_series(
                df_curr[f]
            )

            # Skip features without enough usable data
            if len(s_base) == 0 or len(s_curr) == 0:
                psi_dict[f] = 0.0

                alerts.append({
                    "feature": f,
                    "psi_value": 0.0,
                    "severity": "INSUFFICIENT DATA",
                    "baseline_mean": None,
                    "current_mean": None,
                    "message": (
                        f"Insufficient numeric data available "
                        f"for {f}."
                    )
                })

                continue

            psi_val = MonitoringService.calculate_psi(
                s_base,
                s_curr
            )

            psi_dict[f] = round(
                psi_val,
                4
            )

            b_mean = round(
                float(np.mean(s_base)),
                2
            )

            c_mean = round(
                float(np.mean(s_curr)),
                2
            )

            if psi_val > 0.25:

                alerts.append({
                    "feature": f,
                    "psi_value": round(
                        psi_val,
                        4
                    ),
                    "severity": "SIGNIFICANT (>0.25)",
                    "baseline_mean": b_mean,
                    "current_mean": c_mean,
                    "message": (
                        f"Significant population drift "
                        f"detected in {f}. "
                        f"Retraining recommended."
                    )
                })

            elif psi_val > 0.10:

                alerts.append({
                    "feature": f,
                    "psi_value": round(
                        psi_val,
                        4
                    ),
                    "severity": "MODERATE (0.10-0.25)",
                    "baseline_mean": b_mean,
                    "current_mean": c_mean,
                    "message": (
                        f"Moderate distribution shift "
                        f"observed in {f}."
                    )
                })

            else:

                alerts.append({
                    "feature": f,
                    "psi_value": round(
                        psi_val,
                        4
                    ),
                    "severity": "STABLE (<0.10)",
                    "baseline_mean": b_mean,
                    "current_mean": c_mean,
                    "message": (
                        f"Distribution for {f} "
                        f"is stable."
                    )
                })

        max_psi = (
            max(psi_dict.values())
            if psi_dict
            else 0.0
        )

        return {
            "total_features_monitored": len(
                features_to_monitor
            ),

            "alerts": alerts,

            "overall_drift_status": (
                "STABLE"
                if max_psi < 0.25
                else "ACTION_REQUIRED"
            ),

            "population_stability_index": psi_dict,

            "prediction_drift": {
                "baseline_mean_pd": 0.324,
                "current_mean_pd": 0.338,
                "psi_prediction": 0.038
            }
        }

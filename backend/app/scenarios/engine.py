import pandas as pd
import numpy as np
from typing import Dict, Any
from backend.app.schemas.scenario import ScenarioResult


class ScenarioEngine:
    """Executes dynamic stress testing by modifying borrower attributes
    and re-running the full prediction pipeline.
    """

    @staticmethod
    def get_risk_band(pd_val: float) -> str:
        if pd_val < 0.05:
            return "LOW"
        elif pd_val < 0.15:
            return "MEDIUM"
        elif pd_val < 0.30:
            return "HIGH"
        return "CRITICAL"

    def simulate(
        self,
        base_loan_dict: Dict[str, Any],
        scenario_name: str,
        feature_engineer,
        calibrated_model,
        delta_income_pct: float = 0.0,
        delta_int_rate_bps: float = 0.0,
        delta_dti_pct: float = 0.0,
        delta_employment_years: float = 0.0
    ) -> ScenarioResult:

        # 1. Base borrower data
        df_base = pd.DataFrame([base_loan_dict])

        # 2. Normalize numeric fields
        numeric_fields = [
            "annual_inc",
            "int_rate",
            "dti",
            "loan_amnt",
            "installment",
            "revol_util",
            "fico",
            "fico_score",
            "emp_length_years"
        ]

        for field in numeric_fields:
            if field in df_base.columns:
                df_base[field] = (
                    df_base[field]
                    .astype(str)
                    .str.replace("$", "", regex=False)
                    .str.replace(",", "", regex=False)
                    .str.replace("%", "", regex=False)
                    .str.strip()
                )

                df_base[field] = pd.to_numeric(
                    df_base[field],
                    errors="coerce"
                )

        # 3. Base prediction
        X_base = feature_engineer.transform(df_base)

        base_pd = float(
            calibrated_model.predict_proba(X_base)[0, 1]
        )

        base_band = self.get_risk_band(base_pd)

        # 4. Create shocked borrower
        df_shocked = df_base.copy()

        # Income shock
        if (
            "annual_inc" in df_shocked.columns
            and pd.notna(df_shocked.loc[0, "annual_inc"])
        ):
            curr_inc = float(
                df_shocked.loc[0, "annual_inc"]
            )

            df_shocked.loc[0, "annual_inc"] = max(
                1000.0,
                curr_inc * (
                    1.0 + delta_income_pct / 100.0
                )
            )

        # Interest-rate shock
        if (
            "int_rate" in df_shocked.columns
            and pd.notna(df_shocked.loc[0, "int_rate"])
        ):
            curr_rate = float(
                df_shocked.loc[0, "int_rate"]
            )

            df_shocked.loc[0, "int_rate"] = max(
                1.0,
                curr_rate + delta_int_rate_bps / 100.0
            )

        # DTI shock
        if (
            "dti" in df_shocked.columns
            and pd.notna(df_shocked.loc[0, "dti"])
        ):
            curr_dti = float(
                df_shocked.loc[0, "dti"]
            )

            df_shocked.loc[0, "dti"] = max(
                0.0,
                curr_dti + delta_dti_pct
            )

        # Employment shock
        if (
            "emp_length_years" in df_shocked.columns
            and pd.notna(df_shocked.loc[0, "emp_length_years"])
        ):
            curr_emp = float(
                df_shocked.loc[0, "emp_length_years"]
            )

            df_shocked.loc[0, "emp_length_years"] = max(
                0.0,
                curr_emp + delta_employment_years
            )

        # 5. Re-run feature engineering
        X_shocked = feature_engineer.transform(df_shocked)

        # 6. Scenario prediction
        scenario_pd = float(
            calibrated_model.predict_proba(X_shocked)[0, 1]
        )

        scenario_band = self.get_risk_band(
            scenario_pd
        )

        # 7. Probability change in percentage points
        delta_pd = round(
            (scenario_pd - base_pd) * 100.0,
            2
        )

        # 8. Return structured result
        return ScenarioResult(
            loan_id=str(
                base_loan_dict.get(
                    "loan_id",
                    "N/A"
                )
            ),
            scenario_name=scenario_name,

            base_pd=round(
                base_pd,
                4
            ),

            scenario_pd=round(
                scenario_pd,
                4
            ),

            delta_pd=delta_pd,

            base_risk_band=base_band,

            scenario_risk_band=scenario_band,

            risk_band_transition=(
                f"{base_band} -> {scenario_band}"
            ),

            modified_features={
                "annual_inc": (
                    df_shocked.loc[0, "annual_inc"]
                    if "annual_inc" in df_shocked.columns
                    else None
                ),

                "int_rate": (
                    df_shocked.loc[0, "int_rate"]
                    if "int_rate" in df_shocked.columns
                    else None
                ),

                "dti": (
                    df_shocked.loc[0, "dti"]
                    if "dti" in df_shocked.columns
                    else None
                )
            }
        )
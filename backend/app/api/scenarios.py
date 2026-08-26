from fastapi import APIRouter, HTTPException
from backend.app.schemas.scenario import ScenarioRequest, MultiScenarioCompareRequest
from backend.app.services.model_service import ModelService
from backend.app.services.loan_service import LoanService
from backend.app.scenarios.engine import ScenarioEngine

router = APIRouter(prefix="/scenarios", tags=["Scenarios"])

@router.post("")
def run_scenario(req: ScenarioRequest):
    detail = LoanService.get_loan_detail(req.loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {req.loan_id} not found")
    bundle = ModelService.get_or_train_demo_pipeline()
    engine = ScenarioEngine()
    
    result = engine.simulate(
        base_loan_dict=detail["raw_attributes"],
        scenario_name="Custom User Shock",
        feature_engineer=bundle["feature_engineer"],
        calibrated_model=bundle["calibrated_model"],
        delta_income_pct=req.delta_income_pct,
        delta_int_rate_bps=req.delta_int_rate_bps,
        delta_dti_pct=req.delta_dti_pct,
        delta_employment_years=req.delta_employment_years
    )
    return result

@router.post("/compare")
def compare_scenarios(req: MultiScenarioCompareRequest):
    detail = LoanService.get_loan_detail(req.loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {req.loan_id} not found")
    bundle = ModelService.get_or_train_demo_pipeline()
    engine = ScenarioEngine()
    
    presets = [
        ("Base Case", 0.0, 0.0, 0.0, 0.0),
        ("Optimistic (Income +15%, Rate -100bps)", 15.0, -100.0, -5.0, 1.0),
        ("Moderate Stress (Income -10%, Rate +200bps)", -10.0, 200.0, 5.0, 0.0),
        ("Severe Stagflation (Income -25%, Rate +400bps, DTI +15%)", -25.0, 400.0, 15.0, -2.0)
    ]
    
    comp_table = []
    for s_name, d_inc, d_rate, d_dti, d_emp in presets:
        res = engine.simulate(
            base_loan_dict=detail["raw_attributes"],
            scenario_name=s_name,
            feature_engineer=bundle["feature_engineer"],
            calibrated_model=bundle["calibrated_model"],
            delta_income_pct=d_inc,
            delta_int_rate_bps=d_rate,
            delta_dti_pct=d_dti,
            delta_employment_years=d_emp
        )
        comp_table.append(res)
        
    return {
        "loan_id": req.loan_id,
        "base_pd": comp_table[0].base_pd,
        "base_risk_band": comp_table[0].base_risk_band,
        "comparison_table": comp_table
    }

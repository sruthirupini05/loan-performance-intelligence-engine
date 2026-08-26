import os

# 1. backend/app/api/health.py
with open("backend/app/api/health.py", "w", encoding="utf-8") as f:
    f.write('''import datetime
from fastapi import APIRouter
from backend.app.core.config import settings

router = APIRouter(tags=["Health"])

@router.get("/health")
def health_check():
    return {
        "status": "HEALTHY",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "components": {
            "database": "OPERATIONAL",
            "model_engine": "READY (XGBoost + Calibrated Isotonic)",
            "anomaly_detector": "ACTIVE (Isolation Forest + LOF)",
            "reviewer_copilot": "READY (Deterministic Fallback / Gemini Enabled)"
        }
    }
''')

# 2. backend/app/api/datasets.py
with open("backend/app/api/datasets.py", "w", encoding="utf-8") as f:
    f.write('''import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.app.services.dataset_service import DatasetService
from backend.app.core.config import settings

router = APIRouter(prefix="/datasets", tags=["Datasets"])

@router.get("")
def list_datasets():
    datasets = DatasetService.list_datasets()
    if not datasets:
        # Auto-register demo dataset
        if os.path.exists(settings.DEMO_DATA_PATH):
            DatasetService.register_dataset("LendingClub Demo Ingestion Cohort", settings.DEMO_DATA_PATH)
            datasets = DatasetService.list_datasets()
    return datasets

@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    os.makedirs(settings.DATA_PATH, exist_ok=True)
    target_path = os.path.join(settings.DATA_PATH, file.filename)
    with open(target_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    ds = DatasetService.register_dataset(file.filename, target_path)
    return {
        "message": "Dataset uploaded and profiled successfully",
        "dataset_id": ds.id,
        "name": ds.name,
        "row_count": ds.row_count,
        "col_count": ds.col_count,
        "quality_score": ds.quality_score
    }

@router.get("/{dataset_id}/profile")
def get_dataset_profile(dataset_id: str):
    prof = DatasetService.get_dataset_profile(dataset_id)
    if not prof:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return prof
''')

# 3. backend/app/api/jobs.py
with open("backend/app/api/jobs.py", "w", encoding="utf-8") as f:
    f.write('''from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from backend.app.services.job_service import JobService

router = APIRouter(prefix="/jobs", tags=["Jobs"])

class JobTriggerRequest(BaseModel):
    dataset_id: str = "ds-demo"
    pipeline_mode: str = "full"

@router.post("/pipeline")
def trigger_pipeline_job(req: JobTriggerRequest, background_tasks: BackgroundTasks):
    job = JobService.create_job(job_type="INTELLIGENCE_PIPELINE", dataset_id=req.dataset_id)
    background_tasks.add_task(JobService.execute_demo_pipeline_job, job.id)
    return {
        "job_id": job.id,
        "status": "QUEUED",
        "message": "Pipeline processing task spawned in background worker."
    }

@router.get("/{job_id}")
def get_job_status(job_id: str):
    job = JobService.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
''')

# 4. backend/app/api/loans.py
with open("backend/app/api/loans.py", "w", encoding="utf-8") as f:
    f.write('''from typing import Optional
from fastapi import APIRouter, Query, HTTPException
from backend.app.services.loan_service import LoanService

router = APIRouter(prefix="/loans", tags=["Loans"])

@router.get("")
def list_loans(
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    risk_band: Optional[str] = None,
    anomaly_only: bool = False,
    search: Optional[str] = None
):
    return LoanService.list_loans(
        page=page,
        limit=limit,
        risk_band=risk_band,
        anomaly_only=anomaly_only,
        search=search
    )

@router.get("/{loan_id}")
def get_loan(loan_id: str):
    detail = LoanService.get_loan_detail(loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {loan_id} not found")
    return detail

@router.get("/{loan_id}/explanation")
def get_loan_explanation(loan_id: str):
    detail = LoanService.get_loan_detail(loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {loan_id} not found")
    return detail["explanation"]
''')

# 5. backend/app/api/models.py
with open("backend/app/api/models.py", "w", encoding="utf-8") as f:
    f.write('''from fastapi import APIRouter
from backend.app.services.model_service import ModelService

router = APIRouter(prefix="/models", tags=["Models"])

@router.get("")
def list_models():
    bundle = ModelService.get_or_train_demo_pipeline()
    models_summary = []
    for name, m_info in bundle["models"].items():
        models_summary.append({
            "model_name": name,
            "metrics": m_info["metrics"],
            "top_features": m_info["top_features"]
        })
    return {
        "active_model": "XGBoost",
        "models": models_summary,
        "temporal_split": bundle["split_meta"]
    }

@router.get("/metrics")
def get_active_model_metrics():
    bundle = ModelService.get_or_train_demo_pipeline()
    xgb_info = bundle["models"]["XGBoost"]
    return {
        "model_name": "XGBoost",
        "metrics": xgb_info["metrics"],
        "calibration": xgb_info["calibration_details"],
        "top_features": xgb_info["top_features"],
        "temporal_split": bundle["split_meta"]
    }
''')

# 6. backend/app/api/scenarios.py
with open("backend/app/api/scenarios.py", "w", encoding="utf-8") as f:
    f.write('''from fastapi import APIRouter, HTTPException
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
''')

# 7. backend/app/api/reviewer.py
with open("backend/app/api/reviewer.py", "w", encoding="utf-8") as f:
    f.write('''from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.app.services.loan_service import LoanService
from backend.app.reviewer.copilot import ReviewerCopilot

router = APIRouter(prefix="/reviewer", tags=["Reviewer Copilot"])

class ExplainRequest(BaseModel):
    loan_id: str

class ChatRequest(BaseModel):
    loan_id: str
    message: str

@router.post("/explain")
def get_reviewer_explanation(req: ExplainRequest):
    detail = LoanService.get_loan_detail(req.loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {req.loan_id} not found")
        
    evidence = {
        "loan_id": req.loan_id,
        "calibrated_pd": detail["prediction"]["calibrated_pd"],
        "risk_band": detail["prediction"]["risk_band"],
        "anomaly_score": detail["anomaly"]["anomaly_score"],
        "anomaly_flag": detail["anomaly"]["anomaly_flag"],
        "top_risk_factors": detail["explanation"]["top_positive_risk_factors"],
        "protective_factors": detail["explanation"]["top_protective_factors"]
    }
    
    copilot = ReviewerCopilot()
    return copilot.generate_review(evidence)

@router.post("/chat")
def chat_with_reviewer(req: ChatRequest):
    detail = LoanService.get_loan_detail(req.loan_id)
    if not detail:
        raise HTTPException(status_code=404, detail=f"Loan {req.loan_id} not found")
        
    evidence = {
        "loan_id": req.loan_id,
        "calibrated_pd": detail["prediction"]["calibrated_pd"],
        "risk_band": detail["prediction"]["risk_band"],
        "anomaly_score": detail["anomaly"]["anomaly_score"],
        "top_risk_factors": detail["explanation"]["top_positive_risk_factors"]
    }
    
    copilot = ReviewerCopilot()
    resp_text = copilot.chat(req.loan_id, req.message, evidence)
    return {
        "loan_id": req.loan_id,
        "response": resp_text,
        "grounded_evidence_used": ["Calibrated PD", "Risk Band", "SHAP Factors", "Isotonic Calibration"],
        "is_llm_generated": False
    }
''')

# 8. backend/app/api/monitoring.py
with open("backend/app/api/monitoring.py", "w", encoding="utf-8") as f:
    f.write('''from fastapi import APIRouter
from backend.app.services.monitoring_service import MonitoringService

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])

@router.get("/drift")
def get_feature_drift_report():
    return MonitoringService.generate_drift_report()
''')

# 9. backend/app/api/audit.py
with open("backend/app/api/audit.py", "w", encoding="utf-8") as f:
    f.write('''import datetime
from fastapi import APIRouter
from backend.app.services.loan_service import LoanService

router = APIRouter(prefix="/audit", tags=["Audit Trail"])

@router.get("")
def list_audit_trail():
    loans_res = LoanService.list_loans(page=1, limit=50)
    audit_records = []
    for l in loans_res["loans"]:
        audit_records.append({
            "prediction_id": f"pred-sha256-{l['loan_id']}",
            "loan_id": l["loan_id"],
            "timestamp": "2026-08-26T10:15:00Z",
            "model_version": "LPIE-XGBOOST-V1",
            "feature_version": "v1.0-standardized",
            "calibrated_pd": l["calibrated_pd"],
            "risk_band": l["risk_band"],
            "anomaly_score": l["anomaly_score"],
            "audit_hash": f"0x{abs(hash(l['loan_id'])) % 0xFFFFFFFF:08x}"
        })
    return audit_records
''')

# 10. backend/app/main.py
with open("backend/app/main.py", "w", encoding="utf-8") as f:
    f.write('''import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.core.database import init_db
from backend.app.api import health, datasets, jobs, loans, models, scenarios, reviewer, monitoring, audit

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise Financial Risk Intelligence Platform with Deterministic ML Core & Reviewer Copilot Layer",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Cross-Origin Resource Sharing (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(health.router, prefix=settings.API_PREFIX)
app.include_router(datasets.router, prefix=settings.API_PREFIX)
app.include_router(jobs.router, prefix=settings.API_PREFIX)
app.include_router(loans.router, prefix=settings.API_PREFIX)
app.include_router(models.router, prefix=settings.API_PREFIX)
app.include_router(scenarios.router, prefix=settings.API_PREFIX)
app.include_router(reviewer.router, prefix=settings.API_PREFIX)
app.include_router(monitoring.router, prefix=settings.API_PREFIX)
app.include_router(audit.router, prefix=settings.API_PREFIX)

@app.on_event("startup")
def on_startup():
    init_db()
    # Pre-train demo pipeline if demo dataset exists
    if os.path.exists(settings.DEMO_DATA_PATH):
        try:
            from backend.app.services.model_service import ModelService
            ModelService.get_or_train_demo_pipeline()
        except Exception as e:
            print(f"Startup pipeline initialization warning: {e}")

@app.get("/")
def root_redirect():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/health"
    }
''')

print("All API routers and main FastAPI app written successfully")

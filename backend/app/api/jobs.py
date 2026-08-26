from fastapi import APIRouter, BackgroundTasks, HTTPException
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

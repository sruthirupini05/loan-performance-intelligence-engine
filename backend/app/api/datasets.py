import os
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

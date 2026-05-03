import logging

from fastapi import APIRouter, HTTPException, Query

from app.schemas import SimilarDoctorsResponse
from app.services.doctor_targeting_service import DoctorTargetingService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/doctors", tags=["targeting"])
_service = DoctorTargetingService()


@router.get("/similar/{doctor_id}", response_model=SimilarDoctorsResponse)
def similar_doctors(doctor_id: int, top_k: int = Query(8, ge=1, le=25)) -> SimilarDoctorsResponse:
    try:
        return _service.similar_doctors(doctor_id, top_k=top_k)
    except Exception as exc:
        logger.exception("similar doctors failed: %s", exc)
        raise HTTPException(status_code=500, detail="Similarity search failed") from exc

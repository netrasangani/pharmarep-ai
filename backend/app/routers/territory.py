import logging

from fastapi import APIRouter, HTTPException

from app.database import fetch_all
from app.schemas import TerritoryRow

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/territory", tags=["territory"])


@router.get("/summary", response_model=list[TerritoryRow])
def territory_summary() -> list[TerritoryRow]:
    try:
        rows = fetch_all(
            """
            SELECT territory,
                   total_revenue,
                   avg_daily_revenue,
                   day_records,
                   period_start,
                   period_end
            FROM territory_performance_summary
            ORDER BY total_revenue DESC NULLS LAST
            """
        )
        return [TerritoryRow(**r) for r in rows]
    except Exception as exc:
        logger.exception("territory summary failed: %s", exc)
        raise HTTPException(status_code=500, detail="Territory summary failed") from exc

import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from app.schemas import DashboardData
from app.services.analytics_service import AnalyticsService
from app.services.genai_summary_service import GenAISummaryService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["analytics"])
_analytics = AnalyticsService()
_genai = GenAISummaryService()


@router.get("/dashboard-data", response_model=DashboardData)
def dashboard_data() -> DashboardData:
    try:
        return _analytics.dashboard_payload()
    except Exception as exc:
        logger.exception("dashboard failed: %s", exc)
        raise HTTPException(status_code=500, detail="Dashboard aggregation failed") from exc


@router.get("/weekly-briefing")
def weekly_briefing() -> dict[str, Any]:
    """Aggregates dashboard metrics and returns an executive-style narrative (LLM or fallback)."""
    try:
        dash = _analytics.dashboard_payload()
        snapshot: dict[str, Any] = {
            "kpis": dash.kpis,
            "territory_chart": dash.territory_chart,
            "specialty_chart": dash.specialty_chart[:8],
            "declining_count": dash.declining_count,
            "top_doctors": dash.top_doctors,
        }
        text = _genai.weekly_territory_briefing(snapshot)
        return {"briefing": text, "source": snapshot}
    except Exception as exc:
        logger.exception("briefing failed: %s", exc)
        raise HTTPException(status_code=500, detail="Briefing generation failed") from exc

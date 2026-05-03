from datetime import date
from typing import Any

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)


class AskResponse(BaseModel):
    intent: str
    entities: dict[str, Any]
    sql: str | None = None
    explanation: str
    rows: list[dict[str, Any]] = Field(default_factory=list)
    row_count: int = 0


class SimilarDoctor(BaseModel):
    doctor_id: int
    name: str
    specialty: str
    city: str
    tier: str
    similarity: float


class SimilarDoctorsResponse(BaseModel):
    source_doctor_id: int
    neighbors: list[SimilarDoctor]


class TerritoryRow(BaseModel):
    territory: str
    total_revenue: float | None = None
    avg_daily_revenue: float | None = None
    day_records: int | None = None
    period_start: date | None = None
    period_end: date | None = None


class DashboardData(BaseModel):
    kpis: dict[str, Any]
    territory_chart: list[dict[str, Any]]
    specialty_chart: list[dict[str, Any]]
    declining_count: int
    top_doctors: list[dict[str, Any]]
    generated_at: str


class HealthResponse(BaseModel):
    status: str
    service: str

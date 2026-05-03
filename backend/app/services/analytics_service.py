from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.database import fetch_all
from app.schemas import DashboardData

logger = logging.getLogger(__name__)


class AnalyticsService:
    def dashboard_payload(self) -> DashboardData:
        now = datetime.now(timezone.utc).isoformat()

        total_doctors = fetch_one_scalar("SELECT COUNT(*) AS c FROM doctors")
        total_rx_60 = fetch_one_scalar(
            """
            SELECT COUNT(*) AS c FROM prescriptions
            WHERE date >= CURRENT_DATE - INTERVAL '60 days'
            """
        )
        total_visits_30 = fetch_one_scalar(
            """
            SELECT COUNT(*) AS c FROM visits
            WHERE visit_date >= CURRENT_DATE - INTERVAL '30 days'
            """
        )
        declining = fetch_one_scalar("SELECT COUNT(*) AS c FROM declining_prescribers")

        territory_chart = fetch_all(
            """
            SELECT territory,
                   ROUND(total_revenue::numeric, 2) AS total_revenue,
                   ROUND(avg_daily_revenue::numeric, 2) AS avg_daily_revenue
            FROM territory_performance_summary
            ORDER BY total_revenue DESC
            """
        )

        specialty_chart = fetch_all(
            """
            SELECT d.specialty,
                   COUNT(p.id) AS rx_count
            FROM doctors d
            LEFT JOIN prescriptions p
              ON p.doctor_id = d.id AND p.date >= CURRENT_DATE - INTERVAL '60 days'
            GROUP BY d.specialty
            ORDER BY rx_count DESC
            """
        )

        top_doctors = fetch_all(
            """
            SELECT doctor_id, name, specialty, city, prescription_count_60d, total_quantity_60d
            FROM doctor_activity_60_days
            ORDER BY prescription_count_60d DESC NULLS LAST
            LIMIT 8
            """
        )

        kpis = {
            "total_doctors": int(total_doctors or 0),
            "prescriptions_60d": int(total_rx_60 or 0),
            "visits_30d": int(total_visits_30 or 0),
            "declining_prescribers": int(declining or 0),
        }

        return DashboardData(
            kpis=kpis,
            territory_chart=territory_chart,
            specialty_chart=specialty_chart,
            declining_count=int(declining or 0),
            top_doctors=top_doctors,
            generated_at=now,
        )


def fetch_one_scalar(sql: str, params: dict | None = None) -> int | None:
    row = fetch_all(sql, params)
    if not row:
        return None
    first_key = next(iter(row[0]))
    val = row[0][first_key]
    return int(val) if val is not None else None

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, timedelta

from app.database import fetch_all
from app.nlp.entity_extractor import ExtractedEntities
from app.services.query_parser_service import ParsedQuery

logger = logging.getLogger(__name__)


@dataclass
class SqlExecutionResult:
    sql: str
    explanation: str
    rows: list[dict]


class SqlGeneratorService:
    """Maps parsed intents to parameterized SQL templates (no arbitrary SQL generation)."""

    def run(self, parsed: ParsedQuery) -> SqlExecutionResult:
        intent = parsed.intent
        e = parsed.entities
        start_date = date.today()
        if e.timeframe_days:
            start_date = date.today() - timedelta(days=e.timeframe_days)

        if intent == "list_doctors":
            return self._list_doctors(e)
        if intent == "prescription_stats":
            return self._prescription_stats(e, start_date)
        if intent == "top_prescribers":
            return self._top_prescribers(e, start_date)
        if intent == "visits_by_rep":
            return self._visits_by_rep(e, start_date)
        if intent == "territory_revenue":
            return self._territory_revenue(e)
        if intent == "declining_prescribers":
            return self._declining()
        if intent == "doctor_activity":
            return self._doctor_activity()

        return SqlExecutionResult(
            sql="",
            explanation="I could not map that question to a supported analytics query. Try asking about doctors, prescriptions, visits, territories, or declining prescribers.",
            rows=[],
        )

    def _list_doctors(self, e: ExtractedEntities) -> SqlExecutionResult:
        clauses: list[str] = ["1=1"]
        params: dict = {}
        if e.city:
            clauses.append("city ILIKE :city")
            params["city"] = e.city
        if e.specialty:
            clauses.append("specialty ILIKE :specialty")
            params["specialty"] = f"%{e.specialty}%"
        if e.tier:
            clauses.append("tier = :tier")
            params["tier"] = e.tier
        where = " AND ".join(clauses)
        sql = f"""
            SELECT id, name, specialty, city, tier
            FROM doctors
            WHERE {where}
            ORDER BY tier, name
            LIMIT :lim
        """
        params["lim"] = e.limit
        rows = fetch_all(sql, params)
        return SqlExecutionResult(sql=sql.strip(), explanation="Doctors matching your filters.", rows=rows)

    def _prescription_stats(self, e: ExtractedEntities, start: date) -> SqlExecutionResult:
        params: dict = {"start": start}
        drug_clause = ""
        if e.drug:
            drug_clause = "AND drug_name ILIKE :drug"
            params["drug"] = f"%{e.drug}%"
        sql = f"""
            SELECT drug_name,
                   COUNT(*) AS prescription_events,
                   SUM(quantity) AS total_quantity
            FROM prescriptions
            WHERE date >= :start
            {drug_clause}
            GROUP BY drug_name
            ORDER BY total_quantity DESC NULLS LAST
            LIMIT :lim
        """
        params["lim"] = min(e.limit, 50)
        rows = fetch_all(sql, params)
        return SqlExecutionResult(
            sql=sql.strip(),
            explanation="Prescription aggregates for the selected window.",
            rows=rows,
        )

    def _top_prescribers(self, e: ExtractedEntities, start: date) -> SqlExecutionResult:
        params = {"start": start, "lim": e.limit}
        drug_clause = ""
        if e.drug:
            drug_clause = "AND p.drug_name ILIKE :drug"
            params["drug"] = f"%{e.drug}%"
        sql = f"""
            SELECT d.id, d.name, d.specialty, d.city,
                   COUNT(p.id) AS rx_count,
                   SUM(p.quantity) AS total_qty
            FROM doctors d
            JOIN prescriptions p ON p.doctor_id = d.id
            WHERE p.date >= :start
            {drug_clause}
            GROUP BY d.id, d.name, d.specialty, d.city
            ORDER BY total_qty DESC NULLS LAST
            LIMIT :lim
        """
        rows = fetch_all(sql, params)
        return SqlExecutionResult(sql=sql.strip(), explanation="Top prescribing HCPs in the window.", rows=rows)

    def _visits_by_rep(self, e: ExtractedEntities, start: date) -> SqlExecutionResult:
        rep = e.rep_id or "REP-001"
        params = {"start": start, "rep": rep, "lim": e.limit}
        sql = """
            SELECT v.rep_id, d.name AS doctor_name, v.visit_date
            FROM visits v
            JOIN doctors d ON d.id = v.doctor_id
            WHERE v.visit_date >= :start AND v.rep_id = :rep
            ORDER BY v.visit_date DESC
            LIMIT :lim
        """
        rows = fetch_all(sql, params)
        return SqlExecutionResult(
            sql=sql.strip(),
            explanation=f"Recent visits for {rep} (defaulted if not specified).",
            rows=rows,
        )

    def _territory_revenue(self, e: ExtractedEntities) -> SqlExecutionResult:
        params: dict = {"lim": 50}
        clause = ""
        if e.territory:
            clause = "WHERE territory = :territory"
            params["territory"] = e.territory
        sql = f"""
            SELECT territory, total_revenue, avg_daily_revenue, day_records, period_start, period_end
            FROM territory_performance_summary
            {clause}
            ORDER BY total_revenue DESC NULLS LAST
            LIMIT :lim
        """
        rows = fetch_all(sql, params)
        return SqlExecutionResult(sql=sql.strip(), explanation="Territory performance (rolling 90 days in view).", rows=rows)

    def _declining(self) -> SqlExecutionResult:
        sql = """
            SELECT doctor_id, name, specialty, city, tier,
                   scripts_recent_30d, scripts_prev_30d, script_delta
            FROM declining_prescribers
            ORDER BY script_delta ASC
            LIMIT 50
        """
        rows = fetch_all(sql)
        return SqlExecutionResult(sql=sql.strip(), explanation="Prescribers with material week-over-month declines.", rows=rows)

    def _doctor_activity(self) -> SqlExecutionResult:
        sql = """
            SELECT doctor_id, name, specialty, city, tier,
                   prescription_count_60d, total_quantity_60d, last_prescription_date
            FROM doctor_activity_60_days
            ORDER BY prescription_count_60d DESC NULLS LAST
            LIMIT 50
        """
        rows = fetch_all(sql)
        return SqlExecutionResult(sql=sql.strip(), explanation="Doctor activity from the doctor_activity_60_days view.", rows=rows)

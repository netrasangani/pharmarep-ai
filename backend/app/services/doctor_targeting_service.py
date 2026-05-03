from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, datetime

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MaxAbsScaler, OneHotEncoder

from app.database import fetch_all
from app.geo import territory_for_city
from app.schemas import SimilarDoctor, SimilarDoctorsResponse

logger = logging.getLogger(__name__)


@dataclass
class DoctorFeatures:
    doctor_id: int
    name: str
    specialty: str
    city: str
    tier: str
    vector: np.ndarray


class DoctorTargetingService:
    """
    Doctor similarity using prescription frequency, specialty one-hot, recency, and
    territory revenue context (city → territory → rolling revenue from summary view).
    """

    def similar_doctors(self, doctor_id: int, top_k: int = 8) -> SimilarDoctorsResponse:
        rows = fetch_all(
            """
            SELECT d.id AS doctor_id, d.name, d.specialty, d.city, d.tier,
                   a.prescription_count_60d,
                   a.total_quantity_60d,
                   a.last_prescription_date
            FROM doctors d
            LEFT JOIN doctor_activity_60_days a ON a.doctor_id = d.id
            ORDER BY d.id
            """
        )
        if not rows:
            return SimilarDoctorsResponse(source_doctor_id=doctor_id, neighbors=[])

        territory_rows = fetch_all(
            "SELECT territory, total_revenue FROM territory_performance_summary"
        )
        terr_rev = {r["territory"]: float(r["total_revenue"] or 0) for r in territory_rows}
        max_rev = max(terr_rev.values()) if terr_rev else 1.0

        ids = [int(r["doctor_id"]) for r in rows]
        if doctor_id not in ids:
            return SimilarDoctorsResponse(source_doctor_id=doctor_id, neighbors=[])

        specialties = [r["specialty"] or "Unknown" for r in rows]
        enc = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
        spec_mat = enc.fit_transform(np.array(specialties).reshape(-1, 1))

        freq = np.array([float(r["prescription_count_60d"] or 0) for r in rows]).reshape(-1, 1)
        qty = np.array([float(r["total_quantity_60d"] or 0) for r in rows]).reshape(-1, 1)

        recency_days: list[float] = []
        for r in rows:
            last = r["last_prescription_date"]
            if last is None:
                recency_days.append(365.0)
            else:
                if isinstance(last, str):
                    last = datetime.fromisoformat(last).date()
                delta = (date.today() - last).days
                recency_days.append(float(min(delta, 365)))
        recency = np.array(recency_days).reshape(-1, 1)
        recency_score = 1.0 - (recency / 365.0)

        terr_perf: list[float] = []
        for r in rows:
            t = territory_for_city(r["city"] or "")
            terr_perf.append(float(terr_rev.get(t, 0)) / max_rev if t else 0.0)
        terr_col = np.array(terr_perf).reshape(-1, 1)

        tier_scores = {"tier_1": 1.0, "tier_2": 0.66, "tier_3": 0.33}
        tier_vec = np.array(
            [tier_scores.get((r["tier"] or "tier_3").lower(), 0.2) for r in rows]
        ).reshape(-1, 1)

        raw = np.hstack([freq, qty, recency_score, terr_col, tier_vec, spec_mat])
        scaler = MaxAbsScaler()
        scaled = scaler.fit_transform(raw)

        idx = ids.index(doctor_id)
        sims = cosine_similarity(scaled[idx : idx + 1], scaled)[0]
        order = np.argsort(-sims)

        neighbors: list[SimilarDoctor] = []
        for j in order:
            if int(j) == idx:
                continue
            oid = ids[int(j)]
            if oid == doctor_id:
                continue
            neighbors.append(
                SimilarDoctor(
                    doctor_id=oid,
                    name=rows[int(j)]["name"],
                    specialty=rows[int(j)]["specialty"],
                    city=rows[int(j)]["city"],
                    tier=rows[int(j)]["tier"],
                    similarity=float(round(min(1.0, max(0.0, sims[int(j)])), 4)),
                )
            )
            if len(neighbors) >= top_k:
                break

        return SimilarDoctorsResponse(source_doctor_id=doctor_id, neighbors=neighbors)

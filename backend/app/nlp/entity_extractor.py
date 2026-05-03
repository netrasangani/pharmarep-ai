from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, timedelta

from app.database import fetch_all

DRUG_ALIASES = {
    "lipitor": "Lipitor",
    "metformin": "Metformin",
    "humira": "Humira",
    "keytruda": "Keytruda",
    "eliquis": "Eliquis",
    "ozempic": "Ozempic",
    "trulicity": "Trulicity",
    "januvia": "Januvia",
}

SPECIALTY_KEYWORDS = [
    "cardiology",
    "endocrinology",
    "oncology",
    "neurology",
    "primary care",
    "rheumatology",
    "pulmonology",
    "gastroenterology",
]

CITY_NAMES = ["Boston", "Chicago", "Seattle", "Dallas", "Atlanta"]


@dataclass
class ExtractedEntities:
    city: str | None = None
    specialty: str | None = None
    drug: str | None = None
    timeframe_days: int | None = None
    rep_id: str | None = None
    territory: str | None = None
    tier: str | None = None
    limit: int = 20
    extra: dict = field(default_factory=dict)


class EntityExtractor:
    def extract(self, text: str) -> ExtractedEntities:
        lowered = text.lower()
        entities = ExtractedEntities()

        for spec in SPECIALTY_KEYWORDS:
            if spec in lowered:
                entities.specialty = spec.title() if spec != "primary care" else "Primary Care"
                break

        for city in CITY_NAMES:
            if city.lower() in lowered:
                entities.city = city
                break

        for alias, canonical in DRUG_ALIASES.items():
            if re.search(rf"\b{re.escape(alias)}\b", lowered):
                entities.drug = canonical
                break

        m = re.search(r"\b(REP-\d{3})\b", text, re.IGNORECASE)
        if m:
            entities.rep_id = m.group(1).upper()

        terr_map = {
            "northeast": "Northeast",
            "midwest": "Midwest",
            "pacific": "Pacific",
            "southeast": "Southeast",
            "south central": "South Central",
        }
        for k, v in terr_map.items():
            if k in lowered:
                entities.territory = v
                break

        m = re.search(r"\btier[_\s]?([123])\b", lowered)
        if m:
            entities.tier = f"tier_{m.group(1)}"

        if "last year" in lowered or "past year" in lowered:
            entities.timeframe_days = 365
        elif re.search(r"\b(90|ninety)\s*days?\b", lowered):
            entities.timeframe_days = 90
        elif re.search(r"\b(60|sixty)\s*days?\b", lowered):
            entities.timeframe_days = 60
        elif re.search(r"\b(30|thirty)\s*days?\b", lowered) or "last month" in lowered:
            entities.timeframe_days = 30
        elif "last week" in lowered:
            entities.timeframe_days = 7
        elif "this quarter" in lowered or "last quarter" in lowered:
            entities.timeframe_days = 90
        else:
            entities.timeframe_days = 60

        lm = re.search(r"\btop\s+(\d+)\b", lowered)
        if lm:
            entities.limit = min(100, max(1, int(lm.group(1))))

        return entities

    def refresh_cities_from_db(self) -> list[str]:
        rows = fetch_all("SELECT DISTINCT city FROM doctors ORDER BY city")
        return [r["city"] for r in rows]

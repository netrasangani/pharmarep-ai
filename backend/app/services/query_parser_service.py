from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from app.nlp.entity_extractor import EntityExtractor, ExtractedEntities
from app.nlp.intent_classifier import IntentClassifier, IntentResult

logger = logging.getLogger(__name__)


@dataclass
class ParsedQuery:
    intent: str
    intent_confidence: float
    entities: ExtractedEntities
    raw_question: str


class QueryParserService:
    def __init__(self) -> None:
        self._intent = IntentClassifier()
        self._entities = EntityExtractor()

    def parse(self, question: str) -> ParsedQuery:
        intent_res: IntentResult = self._intent.predict(question)
        entities = self._entities.extract(question)
        logger.info(
            "Parsed query intent=%s conf=%.3f city=%s drug=%s",
            intent_res.intent,
            intent_res.confidence,
            entities.city,
            entities.drug,
        )
        return ParsedQuery(
            intent=intent_res.intent,
            intent_confidence=intent_res.confidence,
            entities=entities,
            raw_question=question,
        )

    def to_serializable_entities(self, entities: ExtractedEntities) -> dict[str, Any]:
        return {
            "city": entities.city,
            "specialty": entities.specialty,
            "drug": entities.drug,
            "timeframe_days": entities.timeframe_days,
            "rep_id": entities.rep_id,
            "territory": entities.territory,
            "tier": entities.tier,
            "limit": entities.limit,
        }

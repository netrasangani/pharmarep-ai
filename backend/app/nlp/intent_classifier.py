from __future__ import annotations

import logging
import re
from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)

INTENTS = [
    "list_doctors",
    "prescription_stats",
    "top_prescribers",
    "visits_by_rep",
    "territory_revenue",
    "declining_prescribers",
    "doctor_activity",
    "unknown",
]

TRAINING: list[tuple[str, str]] = [
    ("show all cardiologists in Boston", "list_doctors"),
    ("list endocrinology doctors in Chicago", "list_doctors"),
    ("doctors in Seattle with tier 1", "list_doctors"),
    ("find primary care physicians in Dallas", "list_doctors"),
    ("who are the oncologists in Atlanta", "list_doctors"),
    ("how many prescriptions for Lipitor last 30 days", "prescription_stats"),
    ("total scripts for Metformin this quarter", "prescription_stats"),
    ("prescription volume for Humira", "prescription_stats"),
    ("count prescriptions by drug in last 60 days", "prescription_stats"),
    ("top 10 doctors by prescription count", "top_prescribers"),
    ("highest prescribing doctors for Keytruda", "top_prescribers"),
    ("which doctors wrote the most Eliquis", "top_prescribers"),
    ("visits by rep REP-001 last month", "visits_by_rep"),
    ("show visits for rep REP-005", "visits_by_rep"),
    ("call log for representative", "visits_by_rep"),
    ("territory revenue Midwest", "territory_revenue"),
    ("how is Northeast performing", "territory_revenue"),
    ("sales by territory last 90 days", "territory_revenue"),
    ("which doctors are declining", "declining_prescribers"),
    ("declining prescribers list", "declining_prescribers"),
    ("doctors with drop in scripts", "declining_prescribers"),
    ("doctor activity last 60 days", "doctor_activity"),
    ("recent prescription activity by doctor", "doctor_activity"),
    ("what is the weather", "unknown"),
    ("order pizza", "unknown"),
]


@dataclass
class IntentResult:
    intent: str
    confidence: float


class IntentClassifier:
    """TF-IDF + logistic regression intent classifier (lightweight, no external model download)."""

    def __init__(self) -> None:
        texts, labels = zip(*TRAINING, strict=True)
        self._pipeline: Pipeline = Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(
                        ngram_range=(1, 2),
                        min_df=1,
                        stop_words="english",
                    ),
                ),
                ("clf", LogisticRegression(max_iter=500, class_weight="balanced")),
            ]
        )
        self._pipeline.fit(list(texts), list(labels))
        logger.info("Intent classifier trained on %s examples", len(texts))

    def predict(self, utterance: str) -> IntentResult:
        text = utterance.strip()
        if not text:
            return IntentResult(intent="unknown", confidence=0.0)

        lowered = text.lower()
        if re.search(r"\b(declin|drop|falling|down)\b.*\b(prescrib|script|rx)\b", lowered):
            return IntentResult(intent="declining_prescribers", confidence=1.0)
        if "territory" in lowered or re.search(r"\b(northeast|midwest|pacific|southeast|south central)\b", lowered):
            if "doctor" not in lowered or "revenue" in lowered or "sales" in lowered:
                return IntentResult(intent="territory_revenue", confidence=0.95)

        proba = self._pipeline.predict_proba([text])[0]
        idx = int(np.argmax(proba))
        intent = self._pipeline.classes_[idx]
        confidence = float(proba[idx])
        if intent == "unknown" and confidence < 0.35:
            return IntentResult(intent="unknown", confidence=confidence)
        return IntentResult(intent=intent, confidence=confidence)

from __future__ import annotations

import logging
from textwrap import dedent
from typing import Any

from app.config import get_settings

logger = logging.getLogger(__name__)

EXECUTIVE_PROMPT = dedent(
    """
    You are a pharmaceutical sales operations analyst drafting a concise weekly territory briefing
    for regional leadership. Use only the facts in the JSON data. Structure your answer as:
    1) Executive snapshot (2-3 sentences)
    2) Territory momentum (bullet points)
    3) Risks / declining prescriber focus (bullet points)
    4) Recommended actions for the field force (3 bullets)

    Tone: professional, precise, no speculation beyond the numbers. Do not invent doctors or drugs.
    """
).strip()


class GenAISummaryService:
    def weekly_territory_briefing(self, analytics_snapshot: dict[str, Any]) -> str:
        settings = get_settings()
        prompt = f"{EXECUTIVE_PROMPT}\n\nDATA:\n{analytics_snapshot}"

        if settings.llm_provider.lower() == "openai" and settings.openai_api_key:
            return self._openai_summary(prompt, settings)
        if settings.llm_provider.lower() == "gemini" and settings.gemini_api_key:
            return self._gemini_summary(prompt, settings)

        logger.warning("No LLM API key configured; returning template briefing.")
        return self._fallback_summary(analytics_snapshot)

    def _openai_summary(self, prompt: str, settings: Any) -> str:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=settings.openai_api_key)
            resp = client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You write executive pharma sales briefings."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.35,
                max_tokens=900,
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as exc:
            logger.exception("OpenAI briefing failed: %s", exc)
            return self._fallback_summary_from_error(str(exc))

    def _gemini_summary(self, prompt: str, settings: Any) -> str:
        try:
            import google.generativeai as genai

            genai.configure(api_key=settings.gemini_api_key)
            model = genai.GenerativeModel(settings.gemini_model)
            resp = model.generate_content(prompt)
            return (resp.text or "").strip()
        except Exception as exc:
            logger.exception("Gemini briefing failed: %s", exc)
            return self._fallback_summary_from_error(str(exc))

    def _fallback_summary_from_error(self, err: str) -> str:
        return (
            "Automated LLM summary is unavailable (API error). "
            f"Details: {err}\n\nUse KPI tiles and charts in the dashboard for this week."
        )

    def _fallback_summary(self, data: dict[str, Any]) -> str:
        kpis = data.get("kpis", {})
        terr = data.get("territory_chart", [])
        decl = data.get("declining_count", 0)
        lines = [
            "Executive snapshot: Field analytics are based on seeded demo data. "
            f"Active prescriber base covers {kpis.get('total_doctors', 'N/A')} HCPs with "
            f"{kpis.get('prescriptions_60d', 'N/A')} prescription events in the last 60 days.",
            "",
            "Territory momentum:",
        ]
        for row in terr[:5]:
            lines.append(
                f"- {row.get('territory')}: revenue (90d view) ≈ {row.get('total_revenue')}"
            )
        lines.extend(
            [
                "",
                "Risks:",
                f"- Declining prescriber alerts in view: {decl}",
                "",
                "Recommended actions:",
                "- Prioritize visits on high-tier accounts in lagging territories.",
                "- Refresh messaging on top specialty segments with rising volume.",
                "- Configure LLM keys for narrative weekly briefings.",
            ]
        )
        return "\n".join(lines)

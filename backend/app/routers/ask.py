import logging

from fastapi import APIRouter, HTTPException

from app.schemas import AskRequest, AskResponse
from app.services.query_parser_service import QueryParserService
from app.services.sql_generator_service import SqlGeneratorService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["nlp"])

_parser = QueryParserService()
_sql = SqlGeneratorService()


@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    try:
        parsed = _parser.parse(req.question)
        result = _sql.run(parsed)
        return AskResponse(
            intent=parsed.intent,
            entities=_parser.to_serializable_entities(parsed.entities),
            sql=result.sql or None,
            explanation=result.explanation,
            rows=result.rows,
            row_count=len(result.rows),
        )
    except Exception as exc:
        logger.exception("ask failed: %s", exc)
        raise HTTPException(status_code=500, detail="Query execution failed") from exc

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.logging_conf import setup_logging
from app.routers import analytics, ask, doctors, territory
from app.schemas import HealthResponse

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_settings()
    logger.info("PharmaRep AI API starting")
    yield
    logger.info("PharmaRep AI API shutdown")


app = FastAPI(
    title="PharmaRep AI",
    description="AI-powered pharmaceutical sales intelligence API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ask.router)
app.include_router(doctors.router)
app.include_router(territory.router)
app.include_router(analytics.router)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="pharmarep-api")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s: %s", request.url, exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

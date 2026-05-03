# PharmaRep AI

> Production-style AI-powered pharmaceutical sales intelligence platform.

## Quick Start

```bash
# 1. Copy and fill in your API keys
cp .env.example .env

# 2. Launch all services
docker-compose up --build

# 3. Open Streamlit dashboard
open http://localhost:8501

# 4. FastAPI interactive docs
open http://localhost:8000/docs
```

## Architecture

| Layer | Technology |
|-------|-----------|
| Database | PostgreSQL 15 |
| Backend API | FastAPI + SQLAlchemy |
| NLP | TF-IDF intent classifier + spaCy-style entity extraction |
| Recommendation | Cosine similarity on doctor feature vectors |
| GenAI | Google Gemini / OpenAI GPT-4 |
| Frontend | Streamlit + Plotly |
| Infrastructure | Docker + Docker Compose |

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/ask` | Natural language query → SQL → results |
| GET | `/doctors/similar/{doctor_id}` | Top similar doctors |
| GET | `/territory/summary` | Territory performance summary |
| GET | `/analytics/dashboard-data` | KPIs + chart data |

## Seed Data
Demo data is seeded automatically on first startup — 50 doctors, 500 prescriptions, 200 visits across 5 territories.

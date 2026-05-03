# PharmaRep AI

> Production-style AI-powered pharmaceutical sales intelligence platform — natural language analytics, doctor targeting, and LLM-generated executive briefings.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-green)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![Docker](https://img.shields.io/badge/Docker-Compose-informational)

---

## What it does

PharmaRep AI lets pharmaceutical sales teams query their data in plain English, identify high-value doctors, and receive weekly AI-written territory briefings — all running locally via Docker.

- Ask questions like *"top prescribers for Lipitor in the last 60 days"* and get back SQL results instantly
- Detect declining prescribers automatically using optimised PostgreSQL views
- Find similar doctors using cosine similarity across prescription behaviour, specialty, recency, and territory revenue
- Generate executive-style weekly briefings powered by Google Gemini or OpenAI GPT-4

---

## Quick Start

```bash
# 1. Copy and fill in your API keys
cp .env.example .env

# 2. Launch all services
docker-compose up --build

# 3. Open Streamlit dashboard
http://localhost:8501

# 4. FastAPI interactive docs
http://localhost:8000/docs
```

---

## Project Structure

```
pharmarep-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entry point
│   │   ├── config.py                # Settings via pydantic-settings
│   │   ├── database.py              # SQLAlchemy engine + fetch helpers
│   │   ├── schemas.py               # Pydantic request/response models
│   │   ├── geo.py                   # City → territory mapping
│   │   ├── nlp/
│   │   │   ├── intent_classifier.py # TF-IDF + logistic regression
│   │   │   └── entity_extractor.py  # Regex-based entity extraction
│   │   ├── routers/
│   │   │   ├── ask.py               # /ask endpoint
│   │   │   ├── doctors.py           # /doctors/similar
│   │   │   ├── analytics.py         # /analytics/*
│   │   │   └── territory.py         # /territory/summary
│   │   └── services/
│   │       ├── query_parser_service.py     # Intent + entity → SQL
│   │       ├── sql_generator_service.py    # Safe parameterised SQL builder
│   │       ├── analytics_service.py        # Dashboard KPI aggregation
│   │       ├── doctor_targeting_service.py # Cosine similarity engine
│   │       └── genai_summary_service.py    # LLM briefing generation
│   └── sql/init/
│       ├── 01_schema.sql            # Tables: doctors, prescriptions, visits, territory_sales
│       ├── 02_views.sql             # Optimised analytics views
│       └── 03_seed.sql              # Demo seed data
├── frontend/
│   └── app.py                       # Streamlit dashboard
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Architecture

| Layer | Technology |
|-------|------------|
| Database | PostgreSQL 15 |
| Backend API | FastAPI + SQLAlchemy |
| NLP | TF-IDF intent classifier + regex entity extraction |
| Recommendation | Cosine similarity on doctor feature vectors |
| GenAI | Google Gemini / OpenAI GPT-4 |
| Frontend | Streamlit + Plotly |
| Infrastructure | Docker + Docker Compose |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/ask` | Natural language query → intent → SQL → results |
| GET | `/doctors/similar/{doctor_id}` | Top-K similar doctors by cosine similarity |
| GET | `/territory/summary` | Territory performance summary |
| GET | `/analytics/dashboard-data` | KPIs + chart data |
| GET | `/analytics/weekly-briefing` | LLM-generated executive territory briefing |
| GET | `/health` | Service health check |

---

## Key Features

### Conversational Analytics
Type a plain-English question. The NLP pipeline classifies the intent (e.g. `top_prescribers`, `territory_revenue`, `declining_prescribers`) and extracts entities like drug names, cities, specialties, and time ranges. A safe parameterised SQL query is generated and executed against PostgreSQL.

Supported intents:
- `list_doctors` — filter by city, specialty, tier
- `prescription_stats` — volume by drug and time window
- `top_prescribers` — ranked by script count
- `visits_by_rep` — rep call log activity
- `territory_revenue` — rolling revenue by territory
- `declining_prescribers` — doctors with dropping script trends
- `doctor_activity` — recent prescription activity per HCP

### Doctor Similarity Targeting
Cosine similarity is computed across a feature vector that blends:
- Prescription frequency and quantity (60d)
- Recency score
- Territory revenue context
- Specialty (one-hot encoded)
- Tier weighting

### PostgreSQL Analytics Views
Three optimised views power the dashboard and NLP queries:

- `doctor_activity_60_days` — per-doctor prescription stats over 60 days
- `territory_performance_summary` — rolling 90-day revenue per territory
- `declining_prescribers` — CTE-based lapse detection comparing recent vs prior 30-day script volumes with configurable drop thresholds

### LLM Executive Briefings
Aggregated analytics are passed to Gemini or GPT-4 with a structured prompt. The output is a formatted weekly memo covering:
1. Executive snapshot
2. Territory momentum
3. Declining prescriber risks
4. Recommended field actions

Exportable as a PDF directly from the dashboard.

---

## Sample Questions

| Question | Intent |
|----------|--------|
| Show all cardiologists in Boston | `list_doctors` |
| Top 10 doctors by prescription count | `top_prescribers` |
| How many Lipitor prescriptions in the last 30 days | `prescription_stats` |
| Which doctors are declining | `declining_prescribers` |
| How is the Northeast performing | `territory_revenue` |
| Show visits for REP-005 last month | `visits_by_rep` |

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | Database name |
| `GEMINI_API_KEY` | Google Gemini API key |
| `OPENAI_API_KEY` | OpenAI API key |
| `LLM_PROVIDER` | `gemini` or `openai` |
| `API_BASE_URL` | Backend URL for frontend (default: `http://localhost:8000`) |

---

## Seed Data

Demo data is seeded automatically on first startup:
- 50 doctors across Boston, Chicago, Seattle, Dallas, Atlanta
- 8 drug types: Lipitor, Metformin, Humira, Keytruda, Eliquis, Ozempic, Trulicity, Januvia
- ~520 prescription events over the last 120 days
- ~220 rep visits across 12 reps over 90 days
- 5 territories with daily revenue rows for 90 days

---

## License

MIT

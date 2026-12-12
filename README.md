# ModelPilot

**Intelligent LLMOps & Agent Evaluation Platform**

ModelPilot is a centralized AI Engineering Control Center for routing queries between configured language models, executing a deterministic tool-using agent, evaluating agent behavior, and monitoring persisted AI operations.

## Live demo

- Dashboard: [https://modelpilot-ui-deekshitha.onrender.com](https://modelpilot-ui-deekshitha.onrender.com)
- API: [https://modelpilot-api-deekshitha.onrender.com](https://modelpilot-api-deekshitha.onrender.com)
- API documentation: [https://modelpilot-api-deekshitha.onrender.com/docs](https://modelpilot-api-deekshitha.onrender.com/docs)
- Health: [https://modelpilot-api-deekshitha.onrender.com/health](https://modelpilot-api-deekshitha.onrender.com/health)

The free Render services may take about a minute to wake after being idle. This demo runs in mock mode.

## Problem statement

AI applications need a transparent way to:

- choose an appropriate model for query complexity;
- verify whether an agent selected the right tool and produced the right answer;
- monitor latency, token usage, estimated cost, failures, and evaluation scores.

## Features

- Transparent SIMPLE/MEDIUM/COMPLEX routing rules
- Groq model integration with configurable mock mode
- Token and estimated-cost calculation
- Safe calculator, text summarizer, and structured extractor tools
- Deterministic agent evaluation suite and persisted history
- SQLite-backed LLMOps analytics
- Streamlit dashboard with real backend data
- Docker Compose deployment with persistent SQLite storage

## Architecture

```mermaid
flowchart LR
    UI[Streamlit Dashboard] -->|HTTP| API[FastAPI Backend]
    API --> ROUTER[Intelligent Model Router]
    API --> AGENT[Tool-Using Agent]
    API --> EVAL[Evaluation Engine]
    API --> MONITOR[LLMOps Analytics]
    ROUTER --> GROQ[Groq API or Mock Mode]
    ROUTER --> DB[(SQLite)]
    AGENT --> DB
    EVAL --> DB
    MONITOR --> DB
```

## Technology stack

- Python 3.12
- FastAPI and Uvicorn
- Pydantic
- SQLAlchemy and SQLite
- Groq API through HTTPX
- Pytest
- Streamlit, Plotly, and Pandas
- Docker and Docker Compose

## Folder structure

```text
ModelPilot/
├── backend/
│   ├── api/
│   ├── config.py
│   ├── dependencies.py
│   └── main.py
├── router/
├── agent/
├── evaluator/
├── monitoring/
├── database/
├── frontend/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Local installation on Windows PowerShell

```powershell
cd D:\ModelPilot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Mock mode is enabled by default, so the application runs without paid API credentials.

## Environment configuration

| Variable | Purpose | Default |
|---|---|---|
| `APP_ENV` | Application environment | `development` |
| `DATABASE_URL` | SQLAlchemy SQLite URL | `sqlite:///./data/modelpilot.db` |
| `MODEL_MOCK_MODE` | Use deterministic local responses | `true` |
| `GROQ_API_KEY` | Groq API credential | Empty |
| `GROQ_API_URL` | Groq chat-completions endpoint | Groq endpoint |
| `GROQ_TIMEOUT_SECONDS` | Provider timeout | `20` |

To use Groq, set `MODEL_MOCK_MODE=false` and provide `GROQ_API_KEY` in `.env`. Never commit `.env`.

## Run locally

Terminal 1:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Terminal 2:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run frontend\app.py --server.port 8501
```

Open:

- API documentation: http://127.0.0.1:8000/docs
- Dashboard: http://127.0.0.1:8501
- Health: http://127.0.0.1:8000/health

These localhost URLs are for the local development setup. Use the live demo links above to open the deployed application.

## API endpoints

### General

- `GET /`
- `GET /health`

### Model router

- `POST /api/router/route`
- `GET /api/router/history`
- `GET /api/router/models`

### Agent

- `POST /api/agent/execute`
- `GET /api/agent/history`

### Evaluation

- `POST /api/evaluation/run`
- `GET /api/evaluation/results`
- `GET /api/evaluation/summary`

### Monitoring

- `GET /api/monitoring/overview`
- `GET /api/monitoring/usage`
- `GET /api/monitoring/costs`
- `GET /api/monitoring/latency`

Monitoring endpoints accept optional ISO-8601 `start` and `end` query parameters.

## Example requests

Route a query:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/router/route" -H "Content-Type: application/json" -d "{\"query\":\"Calculate the complexity of designing a distributed cache\"}"
```

Execute an agent task:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/agent/execute" -H "Content-Type: application/json" -d "{\"task\":\"Calculate 12 * 4\"}"
```

Run the core evaluation suite:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/evaluation/run" -H "Content-Type: application/json" -d "{\"suite\":\"core\"}"
```

## Docker

Start Docker Desktop, then run:

```powershell
cd D:\ModelPilot
docker compose up --build
```

Services:

- Backend: http://127.0.0.1:8000
- Frontend: http://127.0.0.1:8501

SQLite data is stored in the `modelpilot_modelpilot_data` Docker volume.

Stop services:

```powershell
docker compose down
```

## Deploy to Render

The root `render.yaml` defines two free Docker web services: the FastAPI backend and Streamlit dashboard. To create them:

1. Push the repository to GitHub.
2. In Render, choose **New → Blueprint** and connect this repository.
3. Review the services defined in `render.yaml` and deploy the Blueprint.
4. Open the live [ModelPilot dashboard](https://modelpilot-ui-deekshitha.onrender.com).

The Blueprint uses mock mode and does not require an API key. The free plan uses ephemeral storage: SQLite history can be lost when a service restarts or redeploys, and free services may sleep while idle. Do not add a Groq key to this public deployment without first protecting the API with authentication and usage limits.

## Testing

Run the complete pytest suite:

```powershell
.\.venv\Scripts\Activate.ps1
pytest -v
```

Tests cover classifier rules, routing decisions, cost calculation, safe tools, agent selection, evaluation metrics, API endpoints, database persistence, monitoring, and mock external calls.

## Screenshots

Add dashboard screenshots to this section after running the application:

- Overview
- Model Router
- Agent Evaluation
- LLMOps Monitoring

## Example use cases

- Compare routing behavior for short and complex prompts.
- Verify calculator, summarizer, and extractor behavior against deterministic tests.
- Review failure categories and latency trends.
- Demonstrate persistent request history after an application restart.

## Future enhancements

- Additional providers and model registries
- Authenticated multi-user workspaces
- Prompt and response guardrails
- Dataset imports for evaluation suites
- Distributed tracing
- LLM-based grading for open-ended cases
- Scheduled evaluations and alerting

## Current implementation checklist

- [x] Project structure and dependencies
- [x] FastAPI application shell
- [x] SQLAlchemy SQLite models and persistence
- [x] Intelligent router and mock Groq mode
- [x] Agent calculator, summarizer, and extractor
- [x] Evaluation engine and history
- [x] LLMOps monitoring APIs
- [x] Streamlit dashboard
- [x] Docker and Compose configuration
- [ ] Docker runtime verification when Docker Desktop is running
- [ ] Optional Groq live-provider verification with credentials

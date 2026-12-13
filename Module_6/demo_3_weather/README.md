# Module 6 — Demo 3: Fault-Tolerant Weather Agent (Retry Middleware)

## Objective
Demonstrate how `ToolRetryMiddleware` automatically retries transient external API failures with exponential backoff inside a LangChain agent instead of failing on the first error.

## How the Code Works
- **`retry_agent.py`**:
  - `get_weather(city)`: Simulates a 50% transient failure rate (`random.random() < 0.5`), then geocodes the city and fetches live current temperature and wind speed from the free Open-Meteo APIs (`geocoding-api.open-meteo.com` and `api.open-meteo.com`).
  - `ToolRetryMiddleware`: Configured with `max_retries=3`, `backoff_factor=2.0`, `initial_delay=1.0`, and `on_failure="continue"` and attached via `create_agent(..., middleware=[retry_middleware])`.
- **`app.py`**: Streamlit UI adding an interactive `Simulated failure rate` slider (`0.0` to `1.0`) and an **Attempt Log** showing each failed/succeeded retry attempt.

## Environment & Prerequisites
- **Python:** 3.14 (`.venv` with `requirements.txt`: `langchain`, `langchain-groq`, `python-dotenv`, `streamlit`, `requests`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY` (Open-Meteo needs no key)

## How to Run (PowerShell)
```powershell
cd "demo_3_weather"   # (or Module_6\runnable_demos\demo_3_weather locally)
Copy-Item .env.example .env
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe retry_agent.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8503
```

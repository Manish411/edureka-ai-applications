# Module 3 — Demo 1 (FastAPI): Prompting Strategies Comparison

## Objective
Serve a FastAPI endpoint that evaluates the same ShopEase customer support question across three prompting strategies (**zero-shot**, **few-shot**, and **step-guided**) using Groq, comparing answers and token usage.

## How the Code Works
- **`schemas.py`**: Defines Pydantic request/response contracts for validated JSON input and output.
- **`service.py`**: Uses `PROMPT_BUILDERS` (`zero-shot`, `few-shot`, `step-guided`) paired with `shared.policy.SYSTEM_PERSONA` and calls `client.chat.completions.create(...)` via `shared.groq_client.get_groq_client()`, returning each strategy's `answer` and `total_tokens`.
- **`main.py`**: Exposes the FastAPI routes and interactive Swagger UI (`/docs`).

## Environment & Prerequisites
- **Python:** 3.14 (shared `.venv` in `Module_3\FastAPI_Groq_Extensions`)
- **Packages:** `Module_3/FastAPI_Groq_Extensions/requirements.txt` (`fastapi`, `uvicorn`, `groq`, `pydantic`, `python-dotenv`)
- **Configuration:** `GROQ_API_KEY` via `Module_3/FastAPI_Groq_Extensions/.env` (or `GROQ_ENV_FILE`)

## How to Run (PowerShell)
From `Module_3\FastAPI_Groq_Extensions`:
```powershell
.\start_demo.ps1 -Demo 1
# Or directly:
.\.venv\Scripts\uvicorn.exe demo1_prompting.main:app --host 127.0.0.1 --port 8101 --reload
```
Open Swagger UI at `http://127.0.0.1:8101/docs`.

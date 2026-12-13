# Module 3 — Demo 2 (FastAPI): Structured Support-Ticket Extraction

## Objective
Extract structured, schema-validated `SupportTicket` JSON objects from unstructured customer emails using Groq forced tool calling and Pydantic validation.

## How the Code Works
- **`schemas.py`**: Defines the `SupportTicket` Pydantic model (categories, fields, and constraints).
- **`service.py`**: Converts `SupportTicket.model_json_schema()` into an OpenAI-compatible `TOOL` definition (`extract_support_ticket`), forces `tool_choice` to call it at `temperature=0`, parses `calls[0].function.arguments`, and validates the payload with `SupportTicket.model_validate(payload)`.
- **`main.py`**: Serves the FastAPI endpoint and Swagger UI (`/docs`).

## Environment & Prerequisites
- **Python:** 3.14 (shared `.venv` in `Module_3\FastAPI_Groq_Extensions`)
- **Packages:** `Module_3/FastAPI_Groq_Extensions/requirements.txt`
- **Configuration:** `GROQ_API_KEY` via `Module_3/FastAPI_Groq_Extensions/.env` (or `GROQ_ENV_FILE`)

## How to Run (PowerShell)
From `Module_3\FastAPI_Groq_Extensions`:
```powershell
.\start_demo.ps1 -Demo 2
# Or directly:
.\.venv\Scripts\uvicorn.exe demo2_structured_extraction.main:app --host 127.0.0.1 --port 8102 --reload
```
Open Swagger UI at `http://127.0.0.1:8102/docs`.

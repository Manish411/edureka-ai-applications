# Module 3 — Demo 3 (FastAPI): Function Routing & Tool Calling

## Objective
Demonstrate the two-turn Groq tool-calling loop where the LLM selects an appropriate backend action (`check_order_status`, `initiate_refund`, `track_shipment`, `escalate_to_human`), application code executes a safe mock handler, and the LLM drafts the final customer reply.

## How the Code Works
- **`schemas.py`**: Defines Pydantic models for incoming customer messages and tool-execution responses.
- **`service.py`**: Declares `TOOLS` schemas and `MOCK_BACKEND` handlers. `route_message()` calls Groq with `tool_choice="auto"`, executes the selected `MOCK_BACKEND[tool_name](**tool_input)`, appends the `tool` role message (`tool_call_id`), and makes a second Groq call to synthesize `final_reply`.
- **`main.py`**: Exposes the FastAPI endpoint and Swagger UI (`/docs`).

## Environment & Prerequisites
- **Python:** 3.14 (shared `.venv` in `Module_3\FastAPI_Groq_Extensions`)
- **Packages:** `Module_3/FastAPI_Groq_Extensions/requirements.txt`
- **Configuration:** `GROQ_API_KEY` via `Module_3/FastAPI_Groq_Extensions/.env` (or `GROQ_ENV_FILE`)

## How to Run (PowerShell)
From `Module_3\FastAPI_Groq_Extensions`:
```powershell
.\start_demo.ps1 -Demo 3
# Or directly:
.\.venv\Scripts\uvicorn.exe demo3_function_routing.main:app --host 127.0.0.1 --port 8103 --reload
```
Open Swagger UI at `http://127.0.0.1:8103/docs`.

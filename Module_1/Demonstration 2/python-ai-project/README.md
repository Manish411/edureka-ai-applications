# Module 1 — Demo 2: Environment Variable & API Key Loading

## Objective
Load runtime configuration (`GROQ_API_KEY`, `MODEL_NAME`, `ENVIRONMENT`) from a local `.env` file rather than hardcoding credentials in Python source files.

## How the Code Works
- **`src/config.py`**: Centralizes configuration loading from environment variables.
- **`src/env_check.py`**: Calls `load_dotenv()` from `python-dotenv`, reads `GROQ_API_KEY`, `MODEL_NAME`, and `ENVIRONMENT` via `os.getenv(...)`, and prints only the first 8 characters (`api_key[:8] + "..."`) to confirm the key is loaded without exposing the secret.

## Environment & Prerequisites
- **Python:** 3.10+ (`.venv`)
- **Packages:** `python-dotenv` (in `requirements.txt`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_1\Demonstration 2\python-ai-project"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set GROQ_API_KEY
.\.venv\Scripts\python.exe src\env_check.py
```

# Module 1 — Demo 2: Environment Variable & API Key Loading

Loads `GROQ_API_KEY`, `MODEL_NAME`, and `ENVIRONMENT` from a local `.env` file using `python-dotenv` and verifies configuration without exposing the full key.

## Run (PowerShell)

```powershell
cd "Module_1\Demonstration 2\python-ai-project"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with your GROQ_API_KEY
.\.venv\Scripts\python.exe src\env_check.py
```

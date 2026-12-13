# Module 1 — Demo 3: Sequential vs. Concurrent Async LLM Calls

Compares sequential `await` calls, concurrent `asyncio.gather()` calls, and fault-tolerant concurrent calls (`return_exceptions=True`) against Groq using `AsyncGroq`.

## Run (PowerShell)

```powershell
cd "Module_1\Demonstration 3\python-ai-project"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with your GROQ_API_KEY
.\.venv\Scripts\python.exe src\sequential_llm_calls.py
.\.venv\Scripts\python.exe src\concurrent_llm_calls.py
.\.venv\Scripts\python.exe src\concurrent_with_errors.py
```

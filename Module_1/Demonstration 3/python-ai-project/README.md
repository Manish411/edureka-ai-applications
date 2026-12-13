# Module 1 — Demo 3: Sequential vs. Concurrent Async LLM Calls

## Objective
Compare sequential `await` execution against concurrent `asyncio.gather()` execution—and fault-tolerant exception handling—when making multiple Groq LLM requests.

## How the Code Works
- **`src/config.py`**: Loads `GROQ_API_KEY` and `MODEL_NAME` from `.env`.
- **`src/sequential_llm_calls.py`**: Loops over `prompts` one by one, awaiting `AsyncGroq.chat.completions.create(...)` sequentially and measuring total elapsed time with `time.perf_counter()`.
- **`src/concurrent_llm_calls.py`**: Schedules all `call_llm(p)` coroutines together and awaits them concurrently via `asyncio.gather(*tasks)` to reduce total wall-clock latency.
- **`src/concurrent_with_errors.py`**: Passes `return_exceptions=True` to `asyncio.gather(...)` and inspects `isinstance(r, Exception)` so one failed call does not crash the entire batch.

## Environment & Prerequisites
- **Python:** 3.10+ (`.venv`)
- **Packages:** `groq`, `python-dotenv` (in `requirements.txt`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_1\Demonstration 3\python-ai-project"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set GROQ_API_KEY
.\.venv\Scripts\python.exe src\sequential_llm_calls.py
.\.venv\Scripts\python.exe src\concurrent_llm_calls.py
.\.venv\Scripts\python.exe src\concurrent_with_errors.py
```

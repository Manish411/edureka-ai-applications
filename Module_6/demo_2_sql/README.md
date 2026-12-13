# Module 6 — Demo 2: SQL Database Agent (Chinook SQLite)

## Objective
Enable a Groq-backed LangChain agent to inspect a SQLite database schema dynamically, generate read-only SQL queries, recover from SQL syntax errors, and answer natural-language questions from query results.

## How the Code Works
- **`download_db.py`**: Downloads the sample `Chinook.db` SQLite database locally if not already present.
- **`sql_agent.py`**:
  - `sql_db_list_tables()`: Lists non-internal tables in `Chinook.db` from `sqlite_master`.
  - `sql_db_schema(table_names)`: Returns `CREATE TABLE` DDL statements for the requested comma-separated tables.
  - `sql_db_query(query)`: Executes a SQL query against `Chinook.db` and returns rows or the error string (allowing the agent to self-correct).
  - `agent`: Compiled via `create_agent()` with `ChatGroq` and a system prompt requiring the agent to check tables and schemas first and forbidding `INSERT`/`UPDATE`/`DELETE`/`DROP`, then streamed via `agent.stream(..., stream_mode="values")`.

## Environment & Prerequisites
- **Python:** 3.14 (`.venv` with `requirements.txt`: `langchain`, `langchain-groq`, `python-dotenv`)
- **Database:** Run `download_db.py` first if `Chinook.db` is not in the folder
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "demo_2_sql"   # (or Module_6\runnable_demos\demo_2_sql locally)
Copy-Item .env.example .env
.\.venv\Scripts\python.exe download_db.py
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe sql_agent.py
```

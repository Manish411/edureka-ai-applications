# Module 8 — Demo 2: SQLite Checkpointing & Crash Recovery (`SqliteSaver`)

## Objective
Persist graph state after every node step to a real SQLite database (`checkpoints.sqlite`) so a multi-step workflow that crashes mid-execution can recover cleanly from its last saved checkpoint without re-running completed steps.

## How the Code Works
- **`sqlite_checkpoint.py` & `app.py`**:
  - `TaskState(TypedDict)`: Tracks `task_name`, `steps`, `current_step`, and `steps_completed`.
  - `run_step(state)` & `route_next(state)`: Loops step-by-step until `current_step == len(steps)`.
  - `SqliteSaver(sqlite3.connect("checkpoints.sqlite", check_same_thread=False))`: Saves a durable checkpoint to disk after every step under `thread_id`.
  - **Recovery (`graph.stream(None, config)`):** Passing `None` as the input alongside the saved `thread_id` tells LangGraph to load the latest checkpoint from SQLite and resume only the remaining steps.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `langgraph`, `langgraph-checkpoint-sqlite`, `python-dotenv`, `streamlit`)
- **API Keys:** None required

## How to Run (PowerShell)
```powershell
cd "Module_8\Demonstration 2\DEMO_2"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe sqlite_checkpoint.py start
.\.venv\Scripts\python.exe sqlite_checkpoint.py resume
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8532
```

# Module 8 — Demo 1: Human Approval Gate (`interrupt` & `Command`)

## Objective
Pause a LangGraph execution mid-flight before a risky action runs, persist the paused state in a checkpointer (`InMemorySaver`), surface an approval prompt to a human, and resume the graph along the approved or cancelled branch using `Command(resume=...)`.

## How the Code Works
- **`approval_gate.py` & `app.py`**:
  - `ActionState(TypedDict)`: Tracks `action`, `decision`, and `result`.
  - `human_approval(state)`: Calls LangGraph's `interrupt({"question": "Approve this action?", "action": state["action"]})` to suspend execution and return `"__interrupt__"` to the caller.
  - `route_decision(state)`: Conditional edge routing `"approve"` -> `execute_action` and anything else -> `cancel_action`.
  - `graph.invoke(Command(resume=decision), config)`: Resumes the exact paused `thread_id` with the human's decision.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `langgraph`, `langchain`, `python-dotenv`, `streamlit`)
- **API Keys:** None required

## How to Run (PowerShell)
```powershell
cd "Module_8\Demonstration 1\DEMO_1"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe approval_gate.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8531
```

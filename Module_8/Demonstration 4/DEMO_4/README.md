# Module 8 — Demo 4: 4-Agent Consulting Workflow (Automated Critic & Human-in-the-Loop Variants)

This folder includes **two complementary variants** of the 4-agent consulting workflow (`Researcher`, `Analyst`, `Critic`, `Report`):

1. **Demo 4A (Automated Critic Loop):** `consulting_graph.py`, `consulting_cli.py`, `app.py` (port `8534`) — the Critic Agent decides `"revise"` vs. `"approve"` automatically.
2. **Demo 4B (Human-in-the-Loop Post-Critic Gate):** `consulting_hitl_graph.py`, `consulting_hitl_cli.py`, `hitl_app.py` (port `8535`) — the Critic Agent provides an advisory score & feedback, then pauses via `interrupt()` so a **human** decides whether to send work back to the Analyst (with optional notes) or approve for the Report Agent (`Command(resume=...)`).

## Graph Flow

```text
Demo 4A (Automated):
  START -> researcher -> analyst <-> critic -> report -> END

Demo 4B (Human-in-the-Loop):
  START -> researcher -> analyst -> critic -> human_review (interrupt)
                            ^                        |
                            +---("revise" + notes)---+---> ("approve") -> report -> END
```

## How the Code Works
- **`consulting_graph.py` / `consulting_cli.py` / `app.py` (Demo 4A):** Uses `CriticReview` structured output and `route_after_critic()` to loop back to `analyst` while `revision_count <= max_revisions`.
- **`consulting_hitl_graph.py` / `consulting_hitl_cli.py` / `hitl_app.py` (Demo 4B):** Adds `human_review_node` (`interrupt({...})`) after `critic_node`, compiled with `InMemorySaver()`, so `route_after_human()` routes based on the human's `Command(resume={"decision": ..., "notes": ...})` instead of the Critic's decision.
- **`test_consulting_graph.py` & `test_consulting_hitl_graph.py`:** Offline `pytest` suites testing both the automated Critic loop and the HITL post-Critic interrupt/resume loop.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `langgraph`, `langchain`, `langchain-groq`, `pydantic`, `python-dotenv`, `streamlit`, `pytest`)
- **Configuration:** `GROQ_API_KEY`, `MODEL_NAME=openai/gpt-oss-120b`, `MAX_REVISIONS=2` in `.env`

## How to Run (PowerShell)
```powershell
cd "Module_8\Demonstration 4\DEMO_4"
$env:PYTHONIOENCODING = 'utf-8'

# Run all offline unit tests
.\.venv\Scripts\python.exe -m pytest -v

# Demo 4A — Automated Critic loop
.\.venv\Scripts\python.exe consulting_cli.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8534

# Demo 4B — Human-in-the-Loop post-Critic gate
.\.venv\Scripts\python.exe consulting_hitl_cli.py
.\.venv\Scripts\python.exe -m streamlit run hitl_app.py --server.port 8535
```

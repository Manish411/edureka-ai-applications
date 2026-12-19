# Module 8 — Demo 4: 4-Agent Consulting Workflow with Critic Feedback Loop

## Objective
Implement a structured multi-agent consulting workflow in **LangGraph** (`Researcher -> Analyst <-> Critic -> Report`) where the **Critic Agent** evaluates the **Analyst Agent's** draft using structured output and routes incomplete work **back to the Analyst** for revision before the **Report Agent** writes the final client brief.

## Graph Flow

```text
START
  └─> researcher (collects semiconductor supplier risk intelligence)
        └─> analyst <──(Critic says "revise" & revisions remain)──┐
              └─> critic (structured CriticReview: approve/revise)┘
                    └─("approve" or max revisions reached)─> report ─> END
```

## How the Code Works
- **`consulting_graph.py`**:
  - `ConsultingState(TypedDict)`: Tracks `client_question`, `research_notes`, `analysis_draft`, `critique_feedback`, `critique_status`, `critique_score`, `revision_count`, `max_revisions`, `history`, and `final_report`.
  - `CriticReview(BaseModel)`: Pydantic schema enforced via `ChatGroq.with_structured_output(CriticReview)` returning `status` (`"approve"` | `"revise"`), `score` (`1..10`), and actionable `feedback`.
  - `route_after_critic()`: Conditional edge returning `"analyst"` if `critique_status == "revise"` and `revision_count <= max_revisions`, otherwise `"report"`.
- **`consulting_cli.py`**: Streams node updates (`stream_mode="updates"`) to display every agent pass and revision loop in the terminal.
- **`app.py`**: Interactive Streamlit UI showing live status updates, the Critic loop trace, and the final client-ready report.
- **`test_consulting_graph.py`**: Fast offline `pytest` tests verifying the `Critic -> Analyst` revision loop and `max_revisions` cap.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `langgraph`, `langchain`, `langchain-groq`, `pydantic`, `python-dotenv`, `streamlit`, `pytest`)
- **Configuration:** `GROQ_API_KEY`, `MODEL_NAME=openai/gpt-oss-120b`, `MAX_REVISIONS=2` in `.env`

## How to Run (PowerShell)
```powershell
cd "Module_8\Demonstration 4\DEMO_4"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe -m pytest -v test_consulting_graph.py
.\.venv\Scripts\python.exe consulting_cli.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8534
```

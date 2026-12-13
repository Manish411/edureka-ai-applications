# Module 7 — Demo 1: Conditional Routing Graph (`StateGraph`)

## Objective
Route incoming ShopEase customer support messages through a classifier node and conditional edges to specialized responder nodes, unit-test individual nodes in isolation, and contrast a fixed `StateGraph` with `create_agent`.

## How the Code Works
- **`shopease_llm.py`**: `get_llm()` reads `.env` and builds a `ChatGroq` model (`MODEL_NAME`, default `openai/gpt-oss-120b`), with optional OpenRouter/Anthropic fallback.
- **`triage_graph.py`**:
  - `TriageState(TypedDict)`: Holds `message`, `category`, and `reply`.
  - `classify(state)`: Prompts the LLM for one label in `CATEGORIES` (`order_status`, `refund_policy`, `shipping`, `product_defect`, `other`), falling back safely to `"other"`.
  - `make_specialist(persona)` & `route(state)`: Builds five specialist nodes and connects `classify` to them via `add_conditional_edges("classify", route, ...)`, exposing compiled `graph = build_graph()`.
- **`test_nodes.py`**: Tests `classify` and `make_specialist(REFUND_PERSONA)` directly as plain Python functions without compiling the graph.
- **`bonus_create_agent.py`**: Contrasts the explicit graph with `create_agent(..., tools=[check_order_status])`.
- **`demo1_routing.py` & `app.py`**: Run sample customer messages via CLI and Streamlit UI.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `requirements.txt`: `langgraph`, `langchain`, `langchain-core`, `langchain-groq`, `python-dotenv`, `streamlit`, `pytest`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_7\runnable_demos\demo_1_routing_graph"
Copy-Item .env.example .env
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe -m pytest -v test_nodes.py
.\.venv\Scripts\python.exe demo1_routing.py
.\.venv\Scripts\python.exe bonus_create_agent.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8511
```

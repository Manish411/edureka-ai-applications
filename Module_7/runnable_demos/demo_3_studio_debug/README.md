# Module 7 — Demo 3: Diagram Export & LangGraph Studio Debugging

## Objective
Generate architecture diagrams directly from a compiled LangGraph object (`graph.mmd` / `graph.png`) and serve the graph locally with `langgraph dev` for live state inspection and step replay in LangGraph Studio.

## How the Code Works
- **`shopease_llm.py` & `triage_graph.py`**: Expose the compiled module-level `graph = build_graph()` object (`TriageState`, `classify`, conditional routing to five specialist nodes).
- **`export_diagram.py`**: Calls `graph.get_graph().draw_mermaid()` to write `graph.mmd` and `draw_mermaid_png()` to save `graph.png`.
- **`langgraph.json`**: Configures LangGraph CLI (`"dependencies": ["."]`, `"graphs": {"shopease_triage": "./triage_graph.py:graph"}`, `"env": ".env"`). See [README_STUDIO.md](README_STUDIO.md) for Studio workflow notes.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `requirements.txt`: `langgraph`, `langchain-core`, `langchain-groq`, `python-dotenv`, `streamlit`, `langgraph-cli[inmem]`, `colorama`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_7\runnable_demos\demo_3_studio_debug"
Copy-Item .env.example .env
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe export_diagram.py
.\.venv\Scripts\langgraph.exe dev --no-browser --port 2024
```
- Local API Docs: `http://127.0.0.1:2024/docs`
- LangGraph Studio UI: `https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024`

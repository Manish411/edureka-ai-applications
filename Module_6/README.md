# Module 6 — Agentic AI, RAG & LCEL Demos

Self-contained Python demonstrations for tool-using agents, RAG with LangGraph, and multi-LLM LCEL chains.

Each demo has its own virtual environment (`.venv`) and reads its Groq credentials from its local `.env` file (copy `.env.example` to `.env`; `.env` is ignored by Git).

- **Demo 1 (`demo_1_research`):** Web search (Bing RSS, no API key required) + restricted AST calculator agent.
- **Demo 2 (`demo_2_sql`):** SQLite tool-calling agent over the Chinook database.
- **Demo 3 (`demo_3_weather`):** Fault-tolerant weather agent using `ToolRetryMiddleware` and Open-Meteo.
- **Demo 4 (`demo_4_rag_langgraph`):** Grounded RAG over local policy Markdown files using Chroma + LangGraph evidence routing.
- **Demo 5 (`demo_5_research_structured`):** Modular folder-structured version of Demo 1 (`src/config.py`, `src/prompts.py`, `src/tools/`, `src/agent/`, `tests/`).
- **Demo 6 (`demo_6_lcel_multi_chain`):** Multi-chain & multi-LLM LCEL pipeline using `|`, `RunnableParallel`, `RunnablePassthrough.assign`, and `RunnableLambda`.

## Demo 1: Research Assistant

```powershell
cd .\demo_1_research
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe research_agent.py
```

For the Streamlit UI:
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```
Example question: `Find a recent estimate for the population of Japan and calculate 2% of it.`

## Demo 2: SQL Agent

```powershell
cd .\demo_2_sql
.\.venv\Scripts\python.exe download_db.py
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe sql_agent.py
```

## Demo 3: Fault-Tolerant Weather Agent

```powershell
cd .\demo_3_weather
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8503
```
Terminal version: `.\.venv\Scripts\python.exe retry_agent.py`

## Demo 4: Grounded RAG with LangChain and LangGraph

```powershell
cd .\demo_4_rag_langgraph
.\.venv\Scripts\python.exe ingest.py
.\.venv\Scripts\python.exe run_demo.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8504
```
See [demo_4_rag_langgraph/README.md](demo_4_rag_langgraph/README.md) for pipeline details.

## Demo 5: Structured Research Assistant

```powershell
cd .\demo_5_research_structured
.\.venv\Scripts\python.exe -m pytest -v
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_cli.py -q "Find a recent estimate for the population of Japan and calculate 2% of it."
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8505
```
See [demo_5_research_structured/README.md](demo_5_research_structured/README.md) for the project layout.

## Demo 6: Multi-Chain & Multi-LLM LCEL Pipeline

```powershell
cd .\demo_6_lcel_multi_chain
.\.venv\Scripts\python.exe -m pytest -v
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_cli.py -t "LangChain Expression Language (LCEL) and RunnableParallel" -a "Python backend engineers"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8506
```
See [demo_6_lcel_multi_chain/README.md](demo_6_lcel_multi_chain/README.md) for pipeline details.

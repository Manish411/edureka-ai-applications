# Module 6 runnable demos

These are runnable local copies of the three uploaded Module 6 demos. The source ZIPs and PDFs one level up were left unchanged.

Each demo has its own Python 3.14 virtual environment and reads its Groq credentials from its local `.env` file. Do not commit `.env`; it is ignored by Git. `.env.example` shows the required variable names.

The research demo uses Bing RSS for no-key web search (the original Tavily key was not configured) and a restricted arithmetic tool. The SQL and weather demos use Groq tool calling. The weather source is Open-Meteo and needs no API key.

## Open in VS Code

Open `Module_6/runnable_demos` in VS Code, then open a terminal in the demo folder you want to run. In VS Code, use **Python: Select Interpreter** and select that demo's `.venv\Scripts\python.exe`. The commands call the virtual environment directly, so activation is optional.

## Demo 1: Research assistant

```powershell
cd .\demo_1_research
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe research_agent.py
```

For the Streamlit UI, run `.\.venv\Scripts\python.exe -m streamlit run app.py` instead. Example question: `Find a recent estimate for the population of Japan and calculate 2% of it.`

## Demo 2: SQL agent

```powershell
cd .\demo_2_sql
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe sql_agent.py
```

`Chinook.db` is already downloaded. To fetch it again if needed, run `.\.venv\Scripts\python.exe download_db.py`.

## Demo 3: Fault-tolerant weather agent

```powershell
cd .\demo_3_weather
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The Streamlit page has a simulated failure-rate slider so learners can see retries. For a terminal version, run `.\.venv\Scripts\python.exe retry_agent.py`.


## Demo 4: Grounded RAG with LangChain and LangGraph

This separate teaching demo retrieves relevant chunks from local ShopEase policy files in Chroma, then routes through a LangGraph evidence gate to either a Groq answer with source citations or an abstention. It complements Demos 1–3 by grounding answers in a private document collection.

```powershell
cd .\demo_4_rag_langgraph
.\.venv\Scripts\python.exe ingest.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The first indexing run downloads the local embedding model. See [the Demo 4 teaching guide](demo_4_rag_langgraph/README.md) for the lecture sequence and explanation script.

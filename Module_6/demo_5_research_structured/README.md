# Module 6, Demo 5: Structured Tool-Using Research Assistant

## Objective
Reorganize Demo 1 (`demo_1_research`) into a modular, testable project layout separating configuration, prompts, tools, agent wiring, and offline unit tests.

## How the Code Works
- **`src/config.py`**: Loads and validates `GROQ_API_KEY`, `MODEL_NAME`, `REQUEST_TIMEOUT_SECONDS`, and `MAX_SEARCH_RESULTS` from `.env` via `get_settings()`.
- **`src/prompts.py`**: Stores `RESEARCH_SYSTEM_PROMPT` separately from Python execution logic.
- **`src/tools/web_search.py` & `src/tools/calculator.py`**: Implement `search_web` (Bing RSS), `read_webpage` (HTTPS-only HTML text extraction), and `calculate` (AST-based arithmetic evaluator blocking arbitrary code execution), exported together as `RESEARCH_TOOLS`.
- **`src/agent/research_agent.py`**: `build_research_agent()` wires `ChatGroq` + `RESEARCH_TOOLS` + prompt; `run_research_query()` invokes the agent and pairs `tool_calls` with `ToolMessage` results via `extract_tool_trace()`.
- **`run_cli.py`, `app.py` & `tests/test_tools.py`**: Shared CLI (`-q` or interactive), Streamlit UI with live tool trace, and offline `pytest` unit tests.
- **Environment:** Python 3.14 (`.venv` with `requirements.txt`), `GROQ_API_KEY` in `.env`.

## Project Structure

```text
demo_5_research_structured/
├── .env.example            # Template showing required environment variables
├── .gitignore              # Excludes .env, .venv/, __pycache__/, .pytest_cache/
├── requirements.txt        # Runtime & test dependencies
├── run_cli.py              # CLI entrypoint (interactive & -q single-query mode)
├── app.py                  # Streamlit UI with live Agent Tool Trace inspection
├── src/
│   ├── config.py           # Loads & validates .env configuration
│   ├── prompts.py          # System prompt definitions
│   ├── tools/
│   │   ├── __init__.py     # Exports RESEARCH_TOOLS
│   │   ├── web_search.py   # search_web (Bing RSS) & read_webpage (HTTPS-only)
│   │   └── calculator.py   # calculate (safe AST evaluator, no eval())
│   └── agent/
│       ├── __init__.py
│       └── research_agent.py  # Wires ChatGroq + tools + prompt & extracts tool traces
└── tests/
    └── test_tools.py       # Offline unit tests for tool safety & trace parsing
```

## Setup & Run (PowerShell)

From `demo_5_research_structured`:

```powershell
# 1. Configure .env
Copy-Item .env.example .env
# Add GROQ_API_KEY in .env

# 2. Run offline unit tests
.\.venv\Scripts\python.exe -m pytest -v

# 3. Run a single non-interactive CLI query
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_cli.py -q "Find a recent estimate for the population of Japan and calculate 2% of it."

# 4. Run the interactive CLI loop
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_cli.py

# 5. Launch the Streamlit UI
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8505
```

# Module 6, Demo 5: Structured Tool-Using Research Assistant

This demo builds on Demo 1 (`demo_1_research`), reorganizing the research assistant into a clean, modular Python project layout suitable for teaching software engineering best practices alongside Agentic AI.

## Project Structure

```text
demo_5_research_structured/
├── .env.example            # Safe template showing required environment variables
├── .gitignore              # Keeps .env, .venv/, and caches out of Git
├── requirements.txt        # Pinned/declared runtime & test dependencies
├── run_cli.py              # Thin CLI entrypoint (interactive & --question mode)
├── app.py                  # Streamlit UI with live tool-call trace inspection
├── src/
│   ├── config.py           # Loads & validates .env configuration
│   ├── prompts.py          # Isolates system instructions from agent code
│   ├── tools/
│   │   ├── __init__.py     # Exports RESEARCH_TOOLS list
│   │   ├── web_search.py   # search_web (Bing RSS) & read_webpage (HTTPS-only)
│   │   └── calculator.py   # calculate (safe AST evaluator, no eval())
│   └── agent/
│       ├── __init__.py
│       └── research_agent.py  # Wires ChatGroq + tools + prompt & extracts tool traces
└── tests/
    └── test_tools.py       # Fast offline unit tests for tool safety & trace parsing
```

## Quick Start (PowerShell)

Open a terminal in `Module_6\runnable_demos\demo_5_research_structured`:

```powershell
# 1. Run offline unit tests
.\.venv\Scripts\python.exe -m pytest -v

# 2. Run a single non-interactive CLI query
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_cli.py -q "Find a recent estimate for the population of Japan and calculate 2% of it."

# 3. Run the interactive CLI loop
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_cli.py

# 4. Run the Streamlit web UI (use port 8505 if 8501 is busy)
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8505
```

---

## How to Explain These Concepts to Learners (15–20 Minute Teaching Guide)

### 1. Start with the Core Analogy: "Brain vs. Hands"
> *"A plain LLM is a brilliant brain in a locked room—it only knows what it memorized during training, and it guesses arithmetic by predicting tokens. Giving the LLM **tools** gives it hands: web search to check today's facts, a browser/reader to inspect a page, and a calculator to compute exact numbers."*

### 2. Explain the Agent Loop (Reason -> Act -> Observe)
Walk through what happens when a user asks: *"Find a recent estimate for the population of Japan and calculate 2% of it."*
1. **Reason:** The model realizes it needs a current number and exact math.
2. **Act (`search_web`):** The model emits a structured tool call `{ "search_terms": "Japan population estimate 2026" }`.
3. **Observe:** Python executes `search_web` and returns titles, snippets, and URLs as a `ToolMessage`.
4. **Act (`read_webpage` — optional):** If snippets aren't enough, it fetches the HTTPS page text.
5. **Act (`calculate`):** Rather than doing mental math, it sends `"122950000 * 0.02"` to Python.
6. **Final Answer:** With verified facts and exact math in context, it writes a cited explanation.

*Tip:* Run `app.py` or `run_cli.py` live and open the **Agent Tool Trace** section so learners actually see each `tool_calls` JSON payload and tool output!

### 3. Explain Why Project Structure Matters (`src/` separation)
Contrast a single-script prototype (`demo_1_research`) with this structured layout:
- **`src/config.py`**: Fails fast with a clear message if `GROQ_API_KEY` is missing; keeps secrets out of code.
- **`src/prompts.py`**: Lets prompt engineers iterate on behavior without touching Python logic.
- **`src/tools/`**: Each tool lives in its own module with a clear docstring (the LLM reads the docstring to decide *when* and *how* to call the tool!).
- **`src/agent/`**: Pure orchestration—wires model + prompt + tools, shared cleanly by *both* `run_cli.py` and `app.py` (no duplicated agent logic).
- **`tests/`**: Proves tools work safely *without* spending LLM tokens or needing internet access.

### 4. Highlight Two Production Safety Lessons in the Code
1. **Why `ast.parse()` instead of `eval()` in `calculator.py`?**
   - An LLM or prompt-injected webpage could pass malicious Python like `__import__('os').system(...)`. Using an AST allowlist permits *only* numbers and arithmetic operators.
2. **Why scheme validation in `web_search.py`?**
   - `read_webpage` enforces `https://` and rejects `http://` or `file://` URLs so an agent cannot be tricked into reading local files on the server.

### 5. Learning Outcomes Check
Ask learners at the end:
- *How does the LLM know what arguments a tool expects?* (Function signature, type hints, and `@tool` docstring.)
- *Why shouldn't an agent do multiplication in text generation?* (Token prediction is probabilistic; a calculator tool is deterministic.)
- *Why separate `src/agent/` from `app.py` and `run_cli.py`?* (So the same tested agent core powers CLI, web UI, or future API endpoints.)

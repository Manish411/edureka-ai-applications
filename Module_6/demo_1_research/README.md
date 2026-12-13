# Module 6 — Demo 1: Tool-Using Research Assistant

## Objective
Build a LangChain tool-calling agent powered by Groq that searches the web for current information, optionally reads public HTTPS pages, and computes exact arithmetic using a safe AST calculator.

## How the Code Works
- **`research_tools.py`**:
  - `lookup_online_sources(search_terms)`: Queries Bing RSS (`https://www.bing.com/search?format=rss`), parses XML `<item>` entries, and returns the top 5 titles, snippets, and URLs (no search API key needed).
  - `open_file(path)`: Validates that `path` uses `https://`, fetches the page, and strips `<script>`, `<style>`, and `<noscript>` tags via `_TextExtractor(HTMLParser)` (capped at 6,000 characters).
  - `calculate(expression)`: Safely evaluates arithmetic expressions using Python's `ast.parse(..., mode="eval")` allowlist instead of `eval()`.
  - `build_agent()`: Wires `ChatGroq` (`MODEL_NAME`, default `openai/gpt-oss-120b`) and the three tools via `create_agent()`.
- **`research_agent.py` & `app.py`**: Provide an interactive CLI loop (`input()`) and a Streamlit web UI calling `build_agent().invoke(...)`.

## Environment & Prerequisites
- **Python:** 3.14 (`.venv` with `requirements.txt`: `langchain`, `langchain-groq`, `python-dotenv`, `streamlit`, `requests`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "demo_1_research"   # (or Module_6\runnable_demos\demo_1_research locally)
Copy-Item .env.example .env
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe research_agent.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```
Example prompt: `Find a recent estimate for the population of Japan and calculate 2% of it.`

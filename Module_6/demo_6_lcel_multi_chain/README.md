# Module 6, Demo 6: Multi-Chain & Multi-LLM LCEL Pipeline

## Objective
Compose **multiple LangChain Expression Language (LCEL) chains** and **three specialized Groq LLMs** into one `Runnable` pipeline using `|`, `RunnableParallel`, `RunnablePassthrough.assign`, `RunnableLambda`, and `StrOutputParser`.

## How the Code Works
- **`src/config.py` & `src/components/llms.py`**: Load `GROQ_API_KEY` and instantiate `ModelBundle` with three distinct `ChatGroq` models: `fast_llm` (`openai/gpt-oss-20b`), `writer_llm` (`openai/gpt-oss-120b`), and `reviewer_llm` (`qwen/qwen3.8-27b`).
- **`src/prompts.py`**: Defines `OUTLINE_PROMPT`, `DEEP_DIVE_PROMPT`, `ANALOGY_AND_PITFALLS_PROMPT`, and `SYNTHESIS_PROMPT`.
- **`src/components/transforms.py`**: Provides pure-Python `RunnableLambda` helpers (`compute_draft_metrics()` for word counts/reading time and `prepare_synthesis_inputs()` for prompt flattening).
- **`src/chains/multi_llm_pipeline.py`**: Connects Stage 1 (`fast_llm` outline) -> Stage 2 (`RunnableParallel` running `writer_llm` + `reviewer_llm` concurrently) -> Stage 3 (`RunnableLambda` metrics) -> Stage 4 (`reviewer_llm` synthesis) via `RunnablePassthrough.assign(...)` and `|`.
- **`run_cli.py`, `app.py` & `tests/test_pipeline.py`**: CLI runner, Streamlit UI showing every stage, and offline `pytest` tests using mock `RunnableLambda` LLMs.
- **Environment:** Python 3.14 (`.venv` with `requirements.txt`), `GROQ_API_KEY` in `.env`.

## Pipeline Architecture

```text
Input: { topic, audience }
  |
  v
[Chain 1] OUTLINE_PROMPT | fast_llm (openai/gpt-oss-20b) | StrOutputParser()
  |  (preserved via RunnablePassthrough.assign)
  v
[Chain 2] RunnableParallel (runs two different LLMs concurrently)
  ├── deep_dive:            DEEP_DIVE_PROMPT | writer_llm (openai/gpt-oss-120b) | StrOutputParser()
  └── analogy_and_pitfalls: ANALOGY_AND_PITFALLS_PROMPT | reviewer_llm (qwen/qwen3.8-27b) | StrOutputParser()
  |
  v
[Chain 3] RunnableLambda(compute_draft_metrics)
  |
  v
[Chain 4] prepare_synthesis_inputs | SYNTHESIS_PROMPT | reviewer_llm (qwen/qwen3.8-27b) | StrOutputParser()
  |
  v
Output: { topic, audience, outline, branches, metrics, final_brief }
```

## Folder Structure

```text
demo_6_lcel_multi_chain/
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── run_cli.py
├── app.py
├── src/
│   ├── config.py
│   ├── prompts.py
│   ├── components/
│   │   ├── llms.py         # Builds fast_llm, writer_llm, reviewer_llm
│   │   └── transforms.py   # Deterministic RunnableLambda transforms
│   └── chains/
│       └── multi_llm_pipeline.py  # Sub-chains + full LCEL pipe composition
└── tests/
    └── test_pipeline.py    # Offline unit tests using RunnableLambda mock LLMs
```

## Setup & Run (PowerShell)

From `demo_6_lcel_multi_chain`:

```powershell
# 1. Configure .env
Copy-Item .env.example .env
# Add GROQ_API_KEY in .env

# 2. Run offline LCEL wiring unit tests
.\.venv\Scripts\python.exe -m pytest -v

# 3. Run the live 3-LLM CLI pipeline
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_cli.py -t "LangChain Expression Language (LCEL) and RunnableParallel" -a "Python backend engineers"

# 4. Run the Streamlit UI
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8506
```

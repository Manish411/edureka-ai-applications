# Module 7 — LangGraph Demonstrations

Stateful workflows, conditional routing, streaming, LangGraph Studio debugging, and cyclic state machines built with LangGraph.

## Recommended: Pre-Configured Groq Demos (`runnable_demos/`)

For self-contained runnable copies configured to use Groq (`GROQ_API_KEY` in `.env`, with Demo 4 running 100% locally without an API key), see [runnable_demos/README.md](runnable_demos/README.md):

1. **`runnable_demos/demo_1_routing_graph`** — Conditional routing (`StateGraph`, `add_conditional_edges`), isolated node tests (`test_nodes.py`), and `create_agent` comparison (`bonus_create_agent.py`).
2. **`runnable_demos/demo_2_streaming`** — `add_messages` reducer and dual-mode streaming (`stream_mode="updates"` and `stream_mode="messages"`).
3. **`runnable_demos/demo_3_studio_debug`** — Mermaid/PNG diagram export (`export_diagram.py`) and local `langgraph dev` server (`langgraph.json`).
4. **`runnable_demos/demo_4_order_state_machine`** — Deterministic multi-gate refund state machine with bounded retries (`MAX_ATTEMPTS = 3`) and human escalation (`escalate`).

## Original OpenRouter / Anthropic Folders (`Demonstration 1`–`4`)

If using the original `Demonstration 1`–`4` folders instead of `runnable_demos/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install `
  -r ".\Demonstration 1\demo1_routing_graph\requirements.txt" `
  -r ".\Demonstration 2\demo2_streaming\requirements.txt" `
  -r ".\Demonstration 3\demo3_studio_debug\requirements.txt"
.\.venv\Scripts\Activate.ps1
```

Demos 1–3 in those original folders expect `OPENROUTER_API_KEY` or `ANTHROPIC_API_KEY` in each demo's `.env` file.

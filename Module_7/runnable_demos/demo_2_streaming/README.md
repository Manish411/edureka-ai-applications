# Module 7 — Demo 2: Streaming Node Updates & Live Tokens

## Objective
Demonstrate LangGraph's `add_messages` state reducer and dual-mode streaming (`stream_mode="updates"` for node progress and `stream_mode="messages"` for live token-by-token LLM output).

## How the Code Works
- **`shopease_llm.py`**: Configures `ChatGroq` (`MODEL_NAME`, default `openai/gpt-oss-120b`) from `.env`.
- **`chat_graph.py`**:
  - `ChatState(TypedDict)`: Uses `messages: Annotated[list, add_messages]` so nodes append messages to history instead of overwriting it.
  - `classify(state)`: Labels the latest `HumanMessage` and appends an internal `AIMessage("(routing to: ...)")`.
  - `respond(state)`: Calls the LLM as the chosen `category` specialist and appends the reply, compiled as `graph = build_graph()`.
- **`demo2_streaming.py` & `app.py`**:
  - Stream node completion events with `graph.stream(inputs, stream_mode="updates")`.
  - Stream live tokens with `graph.stream(inputs, stream_mode="messages")`, filtering by `meta.get("langgraph_node") == "respond"` so internal classifier output is not shown as the final reply.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `requirements.txt`: `langgraph`, `langchain-core`, `langchain-groq`, `python-dotenv`, `streamlit`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_7\runnable_demos\demo_2_streaming"
Copy-Item .env.example .env
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe demo2_streaming.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8512
```

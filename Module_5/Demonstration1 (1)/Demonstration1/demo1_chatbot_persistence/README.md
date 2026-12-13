# Module 5 — Demo 1: Chatbot Persistence & Long-Term Memory (LangGraph)

## Objective
Demonstrate two distinct types of memory in a LangGraph ShopEase support assistant: **short-term thread persistence** (`MemorySaver` checkpointer per `thread_id`) and **durable cross-conversation memory** (`InMemoryStore` keyed by `user_id`).

## How the Code Works
- **`shopease_common.py`**: Loads `.env` and initializes `ChatGroq` (`MODEL_NAME`, default `qwen/qwen3.8-27b`) via `get_llm()`.
- **`graph.py`**:
  - `build_graph()`: Compiles a single-node `StateGraph(MessagesState)` with both `checkpointer=MemorySaver()` and `store=InMemoryStore()`.
  - `chat_node(state, config, *, store)`: Reads `user_id` from `config["configurable"]`, fetches durable facts from `store.get(("customer_facts", user_id), "profile")`, injects them into `PROMPT`, and invokes Groq with full thread `history`.
  - `seed_customer_facts()`: Writes durable customer profile facts into the store across sessions.
- **`demo1_chatbot_cli.py` & `app.py`**: Provide a CLI walkthrough and a Streamlit chat UI for testing multi-turn threads and user profiles.

## Environment & Prerequisites
- **Python:** Virtual environment in `venv/` (or `.venv/`) with `requirements.txt` (`langgraph`, `langchain-groq`, `langchain-core`, `streamlit`, `python-dotenv`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_5\Demonstration1 (1)\Demonstration1\demo1_chatbot_persistence"
Copy-Item .env.example .env
# Edit .env and set GROQ_API_KEY
$env:PYTHONIOENCODING = 'utf-8'
.\venv\Scripts\python.exe demo1_chatbot_cli.py
.\venv\Scripts\python.exe -m streamlit run app.py --server.port 8521
```

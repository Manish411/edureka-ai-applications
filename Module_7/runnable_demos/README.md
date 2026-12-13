# Module 7 Runnable Demos (LangGraph)

Self-contained, runnable local copies of all four Module 7 LangGraph demonstrations. Each demo has its own Python 3.12 virtual environment (`.venv`) and reads its `GROQ_API_KEY` from its local `.env` file (Demos 1–3; Demo 4 runs 100% locally with no API key).

> **Note:** The original ZIPs and folders in `Demonstration 1`–`Demonstration 4` are left unchanged (their `.env` files shipped with placeholder `OPENROUTER_API_KEY` values).

## Demo Objectives

1. **Demo 1 — Conditional Routing Graph (`demo_1_routing_graph`)**
   - *Objective:* Route incoming ShopEase customer support messages through a `classify` node and `add_conditional_edges()` to dedicated specialist nodes (`order_status`, `refund_policy`, `shipping`, `product_defect`, `other`), plus demonstrate unit-testing isolated nodes (`test_nodes.py`) and comparing a `StateGraph` with `create_agent` (`bonus_create_agent.py`).
2. **Demo 2 — Streaming Node Updates & Tokens (`demo_2_streaming`)**
   - *Objective:* Demonstrate LangGraph's `add_messages` state reducer and live streaming via `stream_mode="updates"` (node completion progress) and `stream_mode="messages"` (token-by-token specialist replies) in both CLI and Streamlit.
3. **Demo 3 — Graph Visualization & LangGraph Studio (`demo_3_studio_debug`)**
   - *Objective:* Export the routing graph as Mermaid (`graph.mmd`) / PNG (`graph.png`) and serve it locally via `langgraph dev` (`langgraph.json`) for interactive step-by-step state inspection and replay in LangGraph Studio.
4. **Demo 4 — Order-Processing State Machine (`demo_4_order_state_machine`)**
   - *Objective:* Model a deterministic multi-gate workflow (`validate_order` -> `check_policy` -> `process_refund`) with bounded retries (`MAX_ATTEMPTS = 3`) over a simulated flaky payment gateway and automatic escalation to a human (`escalate`) when retries exhaust.

## Commands to Run & Test Each Demo (PowerShell)

### Demo 1: Conditional Routing Graph
```powershell
cd .\Module_7\runnable_demos\demo_1_routing_graph
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe -m pytest -v test_nodes.py
.\.venv\Scripts\python.exe demo1_routing.py
.\.venv\Scripts\python.exe bonus_create_agent.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8511
```

### Demo 2: Streaming Node-by-Node & Tokens
```powershell
cd .\Module_7\runnable_demos\demo_2_streaming
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe demo2_streaming.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8512
```

### Demo 3: Diagram Export & LangGraph Studio
```powershell
cd .\Module_7\runnable_demos\demo_3_studio_debug
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe export_diagram.py
.\.venv\Scripts\langgraph.exe dev --no-browser --port 2024
```

### Demo 4: Order-Processing State Machine (No API Key Needed)
```powershell
cd .\Module_7\runnable_demos\demo_4_order_state_machine
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe demo4_state_machine.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8514
```

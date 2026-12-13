# Module 7 — Instructor Guide: Stateful Workflows & Agents with LangGraph

## Big Picture: What Is Happening in Module 7?

If **Module 6** taught learners how to build single-loop tool-using agents and LCEL chains, **Module 7** teaches **LangGraph**: how to design AI applications as **explicit, inspectable state graphs** (nodes, typed state, conditional edges, streaming, visual debugging, and retry cycles).

Across all four demonstrations, the class builds around a single realistic domain (**ShopEase customer support & order processing**), progressing step by step from a simple router to a cyclic state machine:

| Demo | Folder (`Module_7/runnable_demos/`) | Core Question Answered | Main LangGraph Concepts |
| :--- | :--- | :--- | :--- |
| **Demo 1** | `demo_1_routing_graph` | *How do we route a request to the right specialist cleanly and test each step?* | `StateGraph`, `TypedDict` state, `add_conditional_edges`, node isolation testing (`test_nodes.py`), `StateGraph` vs `create_agent` |
| **Demo 2** | `demo_2_streaming` | *How do we keep users engaged instead of making them wait for the full graph?* | `Annotated[list, add_messages]` reducer, `stream_mode="updates"`, `stream_mode="messages"` |
| **Demo 3** | `demo_3_studio_debug` | *How do we visualize, inspect, and replay graph runs when something misroutes?* | `draw_mermaid()`, `draw_mermaid_png()`, `langgraph.json`, `langgraph dev` & LangGraph Studio |
| **Demo 4** | `demo_4_order_state_machine` | *How do we combine deterministic rules, bounded retries, and human escalation?* | Pure-Python `StateGraph` (no LLM), multi-gate routing, cyclic retry edge (`MAX_ATTEMPTS = 3`), terminal escalation |

---

## Core Concepts to Teach Learners

### 1. Explicit Control Flow vs. Free-Form Agent Loops
- **Analogy:** A ReAct agent is an employee given a toolbox and asked to figure out the steps on their own. A **LangGraph `StateGraph`** is a **flowchart / playbook**: you explicitly define the steps (nodes), the shared clipboard (`State`), and the decision rules (`edges`).
- **Why it matters in production:** Predictable routing, lower latency/cost (only run the specialist prompt needed), easier unit testing, and safe guardrails.

### 2. Shared State (`TypedDict`) & Reducers (`add_messages`)
- **State (`TriageState`, `OrderState`)** is a typed dictionary passed from node to node. Each node returns only a **partial dict update** (the keys it changed), and LangGraph merges it into state.
- **Reducers (`ChatState.messages`):** By default, returning `{"key": value}` overwrites `key`. Wrapping a list field with `Annotated[list, add_messages]` tells LangGraph to **append** new messages to the conversation history rather than replacing prior messages.

### 3. Conditional Edges (Branching) & Cycles (Loops)
- **`add_conditional_edges(source_node, router_fn, mapping)`** lets a Python function inspect the current state (`state["category"]` or `state["status"]`) and choose the next node dynamically.
- **Cycles (`process_refund` -> `after_refund` -> `process_refund`):** Unlike DAG-only pipelines, LangGraph supports **bounded loops**. Demo 4 demonstrates a safe loop capped by `MAX_ATTEMPTS = 3`, routing to `escalate` instead of looping forever.

### 4. Dual-Mode Streaming (`updates` vs. `messages`)
- **`stream_mode="updates"`** emits one event each time a node finishes (`{"classify": {...}}`), ideal for progress indicators ("Classifying... Drafting reply...").
- **`stream_mode="messages"`** emits `(token, metadata)` tuples as the LLM generates text, allowing the UI to filter by `meta.get("langgraph_node") == "respond"` and stream only the customer-facing reply.

### 5. Graph Observability, Testing & Studio Debugging
- **Node-level testing:** Because nodes are plain Python functions (`def classify(state) -> dict`), learners can test them in isolation (`pytest test_nodes.py`) before running the whole graph.
- **Visualizing & replaying:** `graph.get_graph().draw_mermaid()` generates an exact flowchart from the compiled code, and `langgraph dev` (`langgraph.json`) serves a local API + Studio UI where learners can inspect state at every node and replay from any step.

---

## Demo-by-Demo Walkthrough & Classroom Talking Points

### Demo 1 — Conditional Routing Graph (`demo_1_routing_graph`)
- **What happens:**
  1. `classify` asks the LLM to label the customer's message as one of `order_status`, `refund_policy`, `shipping`, `product_defect`, or `other` (defaulting safely to `other` if unexpected).
  2. `route(state)` returns `state["category"]`, which `add_conditional_edges` maps to one of five specialist nodes built with `make_specialist(PERSONAS[cat])`.
  3. Only the chosen specialist runs, writing `reply` and ending at `END`.
- **Bonus contrast (`bonus_create_agent.py`):** Shows the high-level `create_agent` API with a `check_order_status` tool so learners can compare **fixed routing graphs** (Demo 1) vs. **tool-calling agents** (Module 6 / bonus).
- **Commands:**
  ```powershell
  cd .\Module_7\runnable_demos\demo_1_routing_graph
  $env:PYTHONIOENCODING = 'utf-8'
  .\.venv\Scripts\python.exe -m pytest -v test_nodes.py
  .\.venv\Scripts\python.exe demo1_routing.py
  .\.venv\Scripts\python.exe bonus_create_agent.py
  .\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8511
  ```

### Demo 2 — Streaming Node Updates & Tokens (`demo_2_streaming`)
- **What happens:**
  1. `ChatState` uses `messages: Annotated[list, add_messages]`.
  2. `classify` appends an internal routing note `(routing to: <label>)` to `messages` and sets `category`.
  3. `respond` invokes the LLM with the chosen specialist system prompt and appends the final `AIMessage`.
  4. `demo2_streaming.py` and `app.py` demonstrate **two streaming passes**: first showing node completions (`stream_mode="updates"`), then streaming response tokens (`stream_mode="messages"`) filtered to `langgraph_node == "respond"`.
- **Key question to ask learners:** *"Why do we filter `meta.get('langgraph_node') == 'respond'` in `stream_mode='messages'`?"* (So internal classifier tokens aren't streamed directly into the customer's chat bubble!)
- **Commands:**
  ```powershell
  cd .\Module_7\runnable_demos\demo_2_streaming
  $env:PYTHONIOENCODING = 'utf-8'
  .\.venv\Scripts\python.exe demo2_streaming.py
  .\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8512
  ```

### Demo 3 — Diagram Export & LangGraph Studio (`demo_3_studio_debug`)
- **What happens:**
  1. Uses the same `triage_graph.py` (`graph = build_graph()`), proving that Studio debugging needs zero extra business logic.
  2. `export_diagram.py` prints the Mermaid graph and writes `graph.mmd` and `graph.png`.
  3. `langgraph.json` points `langgraph dev` to `"shopease_triage": "./triage_graph.py:graph"` and `.env`.
- **Classroom payoff:** Run `langgraph dev --no-browser --port 2024`, open Studio (`https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024`), submit a borderline message (e.g., broken blender at day 35), inspect `category` vs. `reply`, and show how developers debug misclassifications visually.
- **Commands:**
  ```powershell
  cd .\Module_7\runnable_demos\demo_3_studio_debug
  $env:PYTHONIOENCODING = 'utf-8'
  .\.venv\Scripts\python.exe export_diagram.py
  .\.venv\Scripts\langgraph.exe dev --no-browser --port 2024
  ```

### Demo 4 — Order-Processing State Machine (`demo_4_order_state_machine`)
- **What happens (100% deterministic Python, no LLM):**
  1. `validate_order`: Rejects order IDs not starting with `SE-` (`BAD-9 -> rejected`).
  2. `check_policy`: Enforces ShopEase's rules (e.g., opened electronics > 30 days -> `rejected`; <= 30 days or unopened <= 45 days -> `eligible`).
  3. `process_refund`: Simulates a flaky payment gateway (~50% failure rate) and increments `attempts`.
  4. `after_refund`: If `refunded`, goes to `END`. If `attempts >= 3` (`MAX_ATTEMPTS`), routes to `escalate` (human handoff); otherwise loops back to `process_refund`.
- **Key lesson:** Not every node in an AI workflow needs an LLM! Combining deterministic business rules, bounded retries, and human escalation is how reliable agentic systems are engineered.
- **Commands:**
  ```powershell
  cd .\Module_7\runnable_demos\demo_4_order_state_machine
  $env:PYTHONIOENCODING = 'utf-8'
  .\.venv\Scripts\python.exe demo4_state_machine.py
  .\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8514
  ```

---

## Suggested 45-Minute Teaching Flow

1. **0–5 min — Framing:** Contrast free-form agent loops (Module 6) with explicit `StateGraph` flowcharts (Module 7).
2. **5–15 min — Demo 1:** Walk through `TriageState`, `classify`, `add_conditional_edges`, `test_nodes.py`, and run `app.py` (`:8511`).
3. **15–25 min — Demo 2:** Explain `add_messages` reducer and run `demo2_streaming.py` / `app.py` (`:8512`) to show `updates` vs. `messages` streaming.
4. **25–33 min — Demo 3:** Run `export_diagram.py` to view `graph.png`/`graph.mmd`, explain `langgraph.json`, and inspect a run via `langgraph dev` (`:2024`).
5. **33–42 min — Demo 4:** Run `demo4_state_machine.py` and `app.py` (`:8514`) multiple times to observe retries (`attempts=1..3`), `refunded`, `rejected`, and `escalated`.
6. **42–45 min — Exit Check:** Ask learners:
   - What is the difference between overwriting a state key and using `add_messages`?
   - Why cap retry edges with `MAX_ATTEMPTS` and add an `escalate` node?
   - When would you choose a `StateGraph` over `create_agent`?

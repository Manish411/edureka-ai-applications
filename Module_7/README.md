# Module 7 — LangGraph Demonstrations

Stateful workflows, conditional routing, streaming, LangGraph Studio debugging, and cyclic state machines built with LangGraph inside [`runnable_demos/`](runnable_demos/README.md).

## Demos Overview

1. **`runnable_demos/demo_1_routing_graph`** — Conditional routing (`StateGraph`, `add_conditional_edges`), isolated node tests (`test_nodes.py`), and `create_agent` comparison (`bonus_create_agent.py`).
2. **`runnable_demos/demo_2_streaming`** — `add_messages` reducer and dual-mode streaming (`stream_mode="updates"` and `stream_mode="messages"`).
3. **`runnable_demos/demo_3_studio_debug`** — Mermaid/PNG diagram export (`export_diagram.py`) and local `langgraph dev` server (`langgraph.json`).
4. **`runnable_demos/demo_4_order_state_machine`** — Deterministic multi-gate refund state machine with bounded retries (`MAX_ATTEMPTS = 3`) and human escalation (`escalate`).

See [runnable_demos/README.md](runnable_demos/README.md) for setup and exact run commands.

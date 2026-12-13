# Module 7 — Demo 4: Order-Processing State Machine (Retries & Escalation)

## Objective
Model a deterministic multi-gate business workflow in LangGraph (no LLM required) featuring fast-fail validation, return-policy enforcement, a bounded cyclic retry loop (`MAX_ATTEMPTS = 3`), and human escalation.

## How the Code Works
- **`order_graph.py`**:
  - `OrderState(TypedDict)`: Tracks `order_id`, `days_since_delivery`, `opened`, `is_electronics`, `status`, `attempts`, and `error`.
  - `validate_order()` & `after_validate()`: Rejects IDs not starting with `"SE-"` immediately (`END`).
  - `check_policy()` & `after_policy()`: Enforces ShopEase's 30-day opened-electronics rule and 30/45-day return windows before allowing `process_refund`.
  - `process_refund()` & `after_refund()`: Simulates a ~50% flaky payment gateway, increments `attempts`, loops back to `process_refund` on failure while `attempts < 3`, or routes to `escalate` (`status="escalated"`) when retries exhaust.
- **`demo4_state_machine.py` & `app.py`**: Run four representative orders (`SE-1001`, `SE-2002`, `SE-3003`, `BAD-9`) via CLI or let users test custom parameters interactively in Streamlit.

## Environment & Prerequisites
- **Python:** 3.12 (`.venv` with `requirements.txt`: `langgraph`, `streamlit`)
- **API Keys:** None required (runs 100% locally)

## How to Run (PowerShell)
```powershell
cd "Module_7\runnable_demos\demo_4_order_state_machine"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe demo4_state_machine.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8514
```

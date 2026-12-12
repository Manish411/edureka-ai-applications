# Module 7 demos

## Setup (PowerShell)

From this folder, create one shared Python 3.12 environment and install the
dependencies used across the demos:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install `
  -r ".\Demonstration 1\demo1_routing_graph\requirements.txt" `
  -r ".\Demonstration 2\demo2_streaming\requirements.txt" `
  -r ".\Demonstration 3\demo3_studio_debug\requirements.txt"
.\.venv\Scripts\Activate.ps1
```

Demos 1–3 use a hosted language model when you submit a message. Put an
`OPENROUTER_API_KEY` or `ANTHROPIC_API_KEY` in the `.env` file inside each of
those demo folders. Keep the `.env` files private. Demo 4 runs entirely locally.

## Run a demo

Run each command from this folder after activating `.venv`:

```powershell
cd ".\Demonstration 1\demo1_routing_graph"
streamlit run app.py
# CLI alternative: python demo1_routing.py
```

```powershell
cd ".\Demonstration 2\demo2_streaming"
streamlit run app.py
# CLI alternative: python demo2_streaming.py
```

```powershell
cd ".\Demonstration 3\demo3_studio_debug"
langgraph dev --no-browser
```

```powershell
cd ".\Demonstration 4\demo4_order_state_machine"
streamlit run app.py
# CLI alternative: python demo4_state_machine.py
```

## What each demo shows

1. **Conditional routing:** classifies a ShopEase support request and sends it
   to a matching specialist node.
2. **Streaming:** displays graph node updates and streams the specialist's reply
   as it is generated.
3. **Studio debugging:** opens the routing graph in LangGraph's local API so
   you can inspect state and replay graph steps in Studio.
4. **Order state machine:** validates an order, checks refund rules, retries a
   simulated payment failure up to three times, and escalates if retries fail.

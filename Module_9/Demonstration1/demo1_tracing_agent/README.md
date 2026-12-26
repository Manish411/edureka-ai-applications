# Demo 1 — Tracing a LangGraph Agent End-to-End in LangSmith

## Setup
```bash
py -m venv venv
.\venv\Scripts\Activate.ps1      # Windows PowerShell
# source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
copy .env.example .env           # then paste your keys
```

## Run
```bash
python demo1_tracing.py          # CLI
python -m streamlit run app.py   # UI
```

## What to look for in LangSmith
Open agent `trial` in the `local` environment. Each customer message is one trace:
`shopease_support_turn` → `shopease_agent` → model calls + `lookup_order_db` /
`load_return_policy` retriever spans. Click any span for its inputs, outputs,
latency and token counts.



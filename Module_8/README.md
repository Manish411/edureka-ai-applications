# Module 8 — Human-in-the-Loop, Checkpointing & Parallel Fan-Out (LangGraph)

Three production-grade LangGraph orchestration demonstrations extracted and configured for local VS Code execution (using Groq for Demo 3):

| Demo | Folder | Core Pattern | LLM / Key Needed | Streamlit Port |
| :--- | :--- | :--- | :--- | :--- |
| **Demo 1** | `Demonstration 1/DEMO_1` | Human Approval Gate (`interrupt` + `Command(resume=...)`) | None (100% local) | `8531` |
| **Demo 2** | `Demonstration 2/DEMO_2` | SQLite Checkpointing & Crash Recovery (`SqliteSaver`) | None (100% local) | `8532` |
| **Demo 3** | `Demonstration 3/DEMO_3` | Parallel Research Fan-Out (`Send` API + `operator.add`) | Groq (`GROQ_API_KEY` in `.env`) | `8533` |
| **Demo 4** | `Demonstration 4/DEMO_4` | 4-Agent Consulting Workflow (`Critic -> Analyst` loop) | Groq (`GROQ_API_KEY` in `.env`) | `8534` |

## Quick Run Commands (PowerShell)

### Demo 1 — Human Approval Gate
```powershell
cd "Module_8\Demonstration 1\DEMO_1"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe approval_gate.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8531
```

### Demo 2 — SQLite Checkpointing & Crash Recovery
```powershell
cd "Module_8\Demonstration 2\DEMO_2"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe sqlite_checkpoint.py start
.\.venv\Scripts\python.exe sqlite_checkpoint.py resume
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8532
```

### Demo 3 — Parallel Research Fan-Out (`Send` API + Groq)
```powershell
cd "Module_8\Demonstration 3\DEMO_3"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe send_fanout.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8533
```

### Demo 4 — 4-Agent Consulting Workflow (Automated Critic & Human-in-the-Loop + Groq)
```powershell
cd "Module_8\Demonstration 4\DEMO_4"
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe -m pytest -v
# Automated Critic loop (4A)
.\.venv\Scripts\python.exe consulting_cli.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8534
# Human-in-the-Loop post-Critic gate (4B)
.\.venv\Scripts\python.exe consulting_hitl_cli.py
.\.venv\Scripts\python.exe -m streamlit run hitl_app.py --server.port 8535
```

## Run in VS Code
Open the workspace root (`7_11_26`) in VS Code, press `Ctrl+Shift+D` (**Run and Debug**), and choose any **Module 8 Demo 1/2/3** configuration.

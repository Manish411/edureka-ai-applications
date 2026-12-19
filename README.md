One note link: https://1drv.ms/o/c/34a07b1482c86235/IgCJ43m5WYuFRrXEC7op2h5DAalmBCfkf4-YrhfzMu1O4m0?e=CpS4Mj

# Edureka AI Applications — Module Demos

Hands-on Python, FastAPI, Streamlit, Gradio, LangChain, Vector DB, and LangGraph demonstrations organized by module.

---

## Repository Overview

| Module | Topic | Key Demos & Folders |
| :--- | :--- | :--- |
| **Module 1** | Python AI Environment & Async LLM Calls | `Module_1/Demonstration 1`–`3`, `Module1_Python_AI_Environment_Demos_1_2_3.ipynb` |
| **Module 2** | FastAPI, Streamlit & Gradio for AI Apps | `Module_2/Demonstration 1` (`fastapi-llm-app`), `Demonstration 2` (`streamlit-ai-streaming`), `Demonstration 3` (`gradio-fastapi-ai-assistant`) |
| **Module 3** | Prompting, Structured Extraction & Tool Routing | `Module_3/README.md`, `Demonstration1`–`3` notebooks, `FastAPI_Groq_Extensions/` |
| **Module 4** | Vector Databases & Semantic Search | `Module_4/Demonstration 1` (`chromadb`), `Demonstration 2` (`faiss`), `Demonstration 3` (`hybrid search`), `Demonstration4` (`umap`) |
| **Module 5** | Persistence, RAG Pipelines & Multi-Query Retrieval | `Module_5/Demonstration1 (1)`–`Demonstration3`, standalone `.ipynb` notebooks |
| **Module 6** | Tool-Using Agents, Structured Pipelines, RAG & LCEL | `Module_6/` (`demo_1_research` through `demo_6_lcel_multi_chain`) |
| **Module 7** | Stateful Workflows & Agents with LangGraph | `Module_7/runnable_demos/` (`demo_1_routing_graph` through `demo_4_order_state_machine`) |
| **Module 8** | Human-in-the-Loop, Checkpointing, Fan-Out & Multi-Agent Loops | `Module_8/Demonstration 1`–`4` (`DEMO_1` through `DEMO_4`) |

---

## General Setup (Windows PowerShell)

1. **Navigate to a demo folder** (each demo is self-contained with its own `requirements.txt` and `.env.example`).
2. **Create and activate a virtual environment** (if not already present):
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. **Configure environment variables:**
   Copy `.env.example` to `.env` inside that demo directory and add your API key (for example `GROQ_API_KEY`).
   ```powershell
   Copy-Item .env.example .env
   ```
4. **Run the demo** using the commands in that module or demo's `README.md`.

---

## Repository Hygiene

- Never commit `.env` files, API keys, `.venv/` folders, large `.db` / vector-store directories, or local PDFs/archives.
- Check each module's `README.md` for demo-specific ports, prerequisites, and run commands.

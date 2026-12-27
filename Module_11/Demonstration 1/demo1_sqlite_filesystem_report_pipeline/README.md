# Demo 1 — Chaining SQLite MCP + Filesystem MCP to Build a Report Pipeline

## Goal
Show **multi-MCP chaining** in its simplest, most useful form: a single agent
connects to **two** MCP servers at once — a read side (SQLite) and a write side
(Filesystem) — and moves data from one to the other in a single reasoning loop.
The result is a "query the database, write the report" pipeline with **no glue
code** between the two servers. The agent itself is the glue.

Scenario: **ShopEase**, an online store. We want an automated sales report
generated straight from the orders database.

## Walkthrough

**Setup (once):**
```bash
pip install -r requirements.txt
cp .env.example .env          # then add your OPENROUTER_API_KEY
python seed_data.py           # builds data/shopease.db
```
> Node.js 18+ must be on PATH (the Filesystem server runs via `npx`).
> The SQLite server runs via `uvx` by default; if `uvx` cannot reach PyPI,
> `pip install mcp-server-sqlite` and set `MCP_SQLITE_COMMAND` in `.env`.

**Run (CLI):**
```bash
python run_pipeline.py
```

**What the code does:**
1. `mcp_servers.py` builds **one** `MultiServerMCPClient` describing both
   servers — `shopdb` (SQLite) and `files` (Filesystem, sandboxed to `data/`).
2. `client.get_tools()` returns **all 20 tools** from both servers as one flat
   list (6 SQLite + 14 Filesystem).
3. `create_agent(llm, tools)` builds a LangGraph ReAct agent over that list.
4. The agent reads the task, calls `read_query` a few times to pull revenue,
   top product and orders-by-city, then calls `write_file` to save the report.

## Expected Output
The CLI prints the loaded tool names, the agent's final message, and the report
contents. A file appears at `data/shopease_sales_report.md` similar to:

```markdown
# ShopEase Sales Report

## Revenue by Category
| Category    | Revenue (₹) |
|-------------|-------------|
| Fitness     | 7,092       |
| Electronics | 6,391       |
| ...         | ...         |

## Top-Selling Product
Notebook — 10 units sold.

## Orders by City
Bengaluru: 3, Delhi: 3, ...

**Insight:** Fitness is the top revenue category despite lower stock; consider
restocking Yoga Mats.
```
(Exact numbers depend on the seed data; the shape is what matters.)

## UI
```bash
streamlit run app.py
```
The Streamlit app lets you edit the task, runs the pipeline, shows the full
agent trace (each tool call + result), and renders + downloads the final report.

## Key Takeaway
Chaining MCP servers does **not** require you to write integration code between
them. You declare the servers, load their tools into one list, and the agent
orchestrates the hand-off. The **Filesystem server is scoped to a single
directory** — the canonical least-privilege pattern for safely chaining a
read source to a write sink.

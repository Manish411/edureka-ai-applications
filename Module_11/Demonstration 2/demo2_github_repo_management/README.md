# Demo 2 — Managing a GitHub Repository via Claude and the GitHub MCP Server

## Goal
Drive a **real GitHub repository** from natural language, using GitHub's
**official** MCP server. The agent can browse code, read and triage issues, and
summarise pull requests — and, when you allow it, create issues and comments.

> **Ecosystem accuracy:** the old npm `@modelcontextprotocol/server-github` was
> **deprecated in April 2025**. This demo uses the current official server,
> `github/github-mcp-server`, in either **remote** (hosted) or **Docker** mode.

Scenario: the ShopEase engineering team wants an assistant that triages the
issue backlog on their repo each morning.

## Walkthrough

**Setup:**
```bash
pip install -r requirements.txt
cp .env.example .env
```
Then in `.env`:
- add an LLM key (`OPENROUTER_API_KEY`),
- add a GitHub **fine-grained PAT** (`GITHUB_PERSONAL_ACCESS_TOKEN`),
- set `GITHUB_REPO` to the repo you want to work on (e.g. `your-org/shopease-web`).

**Two ways to reach the server** (`GITHUB_MCP_MODE`):
| Mode | What runs | Needs |
|------|-----------|-------|
| `remote` (default) | GitHub's hosted server at `https://api.githubcopilot.com/mcp/` over streamable HTTP | just the PAT |
| `docker` | `ghcr.io/github/github-mcp-server` locally over stdio | Docker installed + running |

**Run (CLI):**
```bash
python run_github_agent.py
python run_github_agent.py "Summarise the 3 most recently updated open PRs in my-org/shopease-web"
```

**What the code does:**
1. `github_mcp.py` builds a `MultiServerMCPClient` for whichever mode you chose,
   passing the PAT (Bearer header for remote; `-e` env var for Docker).
2. `client.get_tools()` returns the GitHub toolset (issues, PRs, repos, ...).
3. `create_agent(llm, tools)` runs the task, calling read tools by default.

## Expected Output
For the default triage task, a structured summary like:
```
Open issues in <repo>: 7
Themes:
  • Checkout bugs (3) — #142, #150, #151  [BUG]
  • Search relevance (2) — #133, #148     [FEATURE]
  • Docs (2) — #120, #129                 [CHORE]
Suggested priorities: #151 (payment failure), #142 (cart total), #148 (search)
```
The CLI also prints how many GitHub tools were loaded and a sample of their names.

## UI
```bash
streamlit run app.py
```
Pick a preset (triage issues / summarise PRs / explore repo), edit the task,
and watch the agent's tool calls stream. The sidebar shows whether read-only
mode is on.

## Safety notes (Module 11 topic)
- **Read-only by default** (`GITHUB_READ_ONLY=1`). The agent can look but not touch.
- **Scope the PAT** to only the repos and permissions you need. A fine-grained
  token limited to one repo is far safer than a classic all-scopes token.
- **Trim toolsets** (`GITHUB_TOOLSETS`) so the model sees only relevant tools.

## Key Takeaway
An MCP server turns an entire product API (all of GitHub's REST surface) into a
governed tool list the agent can use — with **auth, scoping, and a read-only
switch handled by the server**, not by your code. Swapping between a hosted
remote server and a local Docker server is a one-line config change.

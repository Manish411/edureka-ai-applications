# Module 10: Commands to Run All Four MCP Demos

All four demos have been extracted from their `.zip` files and configured with clean Python 3.12 virtual environments (`.venv`).

## Important Setup Notes

- **No `.env` API keys required:** All four demos work without any API keys.
  - Demos 1, 3, and 4 are fully local.
  - Demo 2 uses the free public [Open-Meteo](https://open-meteo.com/) API (internet connection required; no key needed).
- **`mcp<2` pinned:** The original course code uses the MCP v1 `FastMCP` API (`from mcp.server.fastmcp import FastMCP`). Each demo's `requirements.txt` pins `mcp[cli]<2` so `mcp==1.30.0` is installed and all four `server.py` files run unmodified.
- **Node.js required for MCP Inspector:** `mcp dev server.py` launches the browser-based MCP Inspector via `npx` (Node.js `v24.21.0` is installed on this machine).
- **Demo 4 note:** In `mcp_demo_4/server.py`, line 40 already has the **fixed** discount formula (`price - (price * (discount_percent / 100))`), so `apply_discount(100, 20)` returns `80.0`. If you want to demonstrate finding the bug live, temporarily remove `/ 100` before the demo, then restore it.

---

## Run via VS Code (Easiest)

- **Interactive MCP Inspector (Recommended for live demos):**
  Press `Ctrl+Shift+P` → **Tasks: Run Task** → choose:
  - `Module 10 Demo 1: MCP Inspector (First Custom Server)`
  - `Module 10 Demo 2: MCP Inspector (Live Weather Server)`
  - `Module 10 Demo 3: MCP Inspector (Permission-Checked File Server)`
  - `Module 10 Demo 4: MCP Inspector (Debuggable Server)`
- **Debug stdio server directly:**
  Open **Run and Debug** (`Ctrl+Shift+D`) and pick the matching `Module 10 Demo ... (MCP stdio)` configuration.

---

## Run from PowerShell Terminal

### Demo 1 — First Custom Server (Tools + Static Resource)

```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration1\mcp_demo_1"
.\.venv\Scripts\mcp.exe dev server.py
```

Direct stdio server (for MCP clients):
```powershell
.\.venv\Scripts\python.exe server.py
```

**What to test in MCP Inspector:**
- Tool `add` → `a=7`, `b=5` → `12`
- Tool `word_count` → `text="MCP makes tools easy"` → `4`
- Tool `reverse_text` → `text="Edureka"` → `akerudE`
- Resource `resource://server-info` → `First Custom Server — exposes add, word_count, and reverse_text tools.`

---

### Demo 2 — Live Weather Resource Server (Dynamic Resource + Tool)

```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration2\mcp_demo_2"
.\.venv\Scripts\mcp.exe dev server.py
```

Direct stdio server:
```powershell
.\.venv\Scripts\python.exe server.py
```

**What to test in MCP Inspector:**
- Resource template `weather://{city}` → try `weather://Nairobi` (or any city)
- Tool `compare_weather` → `city_a="London"`, `city_b="Tokyo"`

---

### Demo 3 — Permission-Checked File Server (Security & Guardrails)

```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration3\mcp_demo_3"
.\.venv\Scripts\mcp.exe dev server.py
```

Direct stdio server:
```powershell
.\.venv\Scripts\python.exe server.py
```

**What to test in MCP Inspector:**
- Tool `list_allowed_directories` → `public_data`, `reports`
- Tool `read_file` (valid) → `directory="reports"`, `filename="q3_summary.txt"` → `Q3 revenue grew 12% year over year.`
- Tool `read_file` (blocked folder) → `directory="secrets"`, `filename="passwords.txt"` → **Access denied** error
- Tool `read_file` (path traversal) → `directory="reports"`, `filename="../secret.txt"` → **Rejected filename** error

---

### Demo 4 — Debuggable Server (Logging to `stderr` + Bug Investigation)

```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration4\mcp_demo_4"
.\.venv\Scripts\mcp.exe dev server.py
```

Direct stdio server:
```powershell
.\.venv\Scripts\python.exe server.py
```

**What to test in MCP Inspector:**
- Tool `calculate_average` → `numbers=[10, 20, 30]` → `20.0`
- Tool `apply_discount` → `price=100`, `discount_percent=20` → `80.0`
- Watch the terminal logs (`stderr`) showing each tool call and result while Inspector **History** shows the clean JSON-RPC request/response.

---

## Recreate Environments (If Needed Later)

If you ever move this folder to another machine, recreate any demo's environment with:

```powershell
uv venv .venv --python 3.12
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

## Individual Layman Presenter Scripts

- [Demo 1 Script](Demonstration1/DEMO_1_LAYMAN_SCRIPT.md)
- [Demo 2 Script](Demonstration2/DEMO_2_LAYMAN_SCRIPT.md)
- [Demo 3 Script](Demonstration3/DEMO_3_LAYMAN_SCRIPT.md)
- [Demo 4 Script](Demonstration4/DEMO_4_LAYMAN_SCRIPT.md)
- [Combined Module 10 Script](Module_10_Layperson_Presenter_Script.md)

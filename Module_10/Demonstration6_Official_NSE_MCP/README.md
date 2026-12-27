# Module 10 Demo 6: No-Code Official NSE India MCP Servers + Groq

This demo connects **directly** to **NSE India's two official remote MCP servers** (published at [nseindia.in/nse-mcp](https://www.nseindia.in/nse-mcp)) over **Streamable HTTP** — **no custom `server.py`, no scraping libraries, and no NSE API key required**.

## Official NSE MCP Endpoints

| Server Name | Official URL | Tools Exposed | Data Provided |
| --- | --- | --- | --- |
| **`cm-market`** | `https://mcp.nseindia.in/cmmkt/mcp` | **18** official tools | Live Capital Market snapshots (~1–3 min delay), quotes, top gainers/losers, market wrap |
| **`nse-bhavcopy`** | `https://mcp.nseindia.in/bhavcopy/cm/mcp` | **25** official tools | ~5 years of End-of-Day Bhavcopy history, 52W range, moving averages, P/E valuation, VIX |

*(To stay within Groq's 8,000 tokens/min on-demand limit, `client_groq.py` curates **15 key tools**—6 from `cm-market` + 9 from `nse-bhavcopy`—while the Streamlit sidebar displays all 43 discovered official tools with ✅ active badges.)*

## Architecture

```mermaid
flowchart LR
    U[User Question] --> H[app.py / client_groq.py<br/>MCP Client]
    H <-->|Curated Tool Schemas<br/>& Tool Calls| G[Groq LLM<br/>openai/gpt-oss-120b]
    H <-->|Streamable HTTP| C[Official NSE Server:<br/>cm-market]
    H <-->|Streamable HTTP| B[Official NSE Server:<br/>nse-bhavcopy]
```

## Commands to Run

### 1. Launch Streamlit UI (Recommended for Class)
```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration6_Official_NSE_MCP"
.\.venv\Scripts\streamlit.exe run app.py --server.port 8541
```

### 2. Run Groq CLI (Single Question)
```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration6_Official_NSE_MCP"
.\.venv\Scripts\python.exe client_groq.py "Give me today's top 3 gainers from live market data, and compare RELIANCE and TCS performance over the last 6 months."
```

### 3. Run Groq CLI (Interactive Mode)
```powershell
.\.venv\Scripts\python.exe client_groq.py
```

### 4. Inspect Official NSE Servers in MCP Inspector (No Python Needed!)
Connect either URL directly inside MCP Inspector (Streamable HTTP transport):
- `https://mcp.nseindia.in/cmmkt/mcp`
- `https://mcp.nseindia.in/bhavcopy/cm/mcp`

## VS Code Tasks
Press `Ctrl+Shift+P` → **Tasks: Run Task**:
- `Module 10 Demo 6: Official NSE MCP + Groq (Streamlit :8541)`
- `Module 10 Demo 6: Official NSE MCP + Groq (CLI)`

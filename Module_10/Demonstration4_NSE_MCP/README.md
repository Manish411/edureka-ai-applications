# Module 10 Demo 4 (Bonus): NSE India Live MCP Server + Groq AI Client

This demo completes the MCP picture for learners:
- **Demos 1–3** showed how to build an MCP **server** and test it in **MCP Inspector**.
- **This demo** connects an **AI model (Groq)** as an **MCP Client** to a **real NSE India live data MCP server**.

## Architecture

```mermaid
flowchart LR
    U[User Question] --> C[client_groq.py<br/>MCP Client]
    C <-->|Tool schemas &<br/>tool calls| G[Groq LLM<br/>openai/gpt-oss-120b]
    C <-->|stdio JSON-RPC| S[server.py<br/>NSE MCP Server]
    S -->|NseKit live feed| N[NSE India Market Data]
```

## Tools & Resources Exposed (`server.py`)
- **Tools:**
  - `get_market_status()` — open/closed status for NSE Capital Market
  - `get_stock_quote(symbol)` — live price, high/low, change, volume (e.g. `RELIANCE`, `TCS`, `INFY`)
  - `compare_stocks(symbol_a, symbol_b)` — side-by-side comparison
  - `get_index_snapshot(index_name)` — live snapshot (`NIFTY 50`, `NIFTY BANK`, `NIFTY IT`)
  - `get_fii_dii_activity()` — latest FII/DII buying and selling flows
- **Resource:**
  - `nse://stock/{symbol}` — read-only live quote resource

## Commands to Run

### 1. Inspect the NSE MCP Server in MCP Inspector
```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration4_NSE_MCP"
.\.venv\Scripts\mcp.exe dev server.py
```

### 2. Run the Groq + NSE MCP Client (Single Question)
```powershell
cd "C:\Users\ankit_aj\Desktop\Work\Edureka\7_11_26\Module_10\Demonstration4_NSE_MCP"
.\.venv\Scripts\python.exe client_groq.py "Compare RELIANCE and TCS on NSE and tell me if the market is open."
```

### 3. Run Interactive Chat Mode
```powershell
.\.venv\Scripts\python.exe client_groq.py
```

### Good Live Questions to Ask Learners
- `"Is the NSE market open right now?"`
- `"What is the current live quote for INFY?"`
- `"Compare RELIANCE and TCS side by side."`
- `"How is NIFTY 50 performing today?"`
- `"Show the latest FII and DII activity on NSE."`

*(Optional: you can also try the community server with 100+ NSE tools using `uvx nsekit-mcp@latest`.)*

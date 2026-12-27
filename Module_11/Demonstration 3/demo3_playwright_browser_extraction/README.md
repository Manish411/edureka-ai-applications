# Demo 3 — Automating Browser Data Extraction with Playwright MCP

## Goal
Turn a live web page into **clean, typed records**. The agent drives a real
browser through the **Playwright MCP server**, reads the page's accessibility
snapshot, and returns a validated `CatalogSnapshot` object — not a wall of text.

Scenario: ShopEase competitive research. We want a structured dump of a
competitor storefront's catalogue (title, price, availability, rating). The
default target is **books.toscrape.com**, a site published specifically for
scraping practice, standing in for a competitor.

## Walkthrough

**Setup:**
```bash
pip install -r requirements.txt
cp .env.example .env          # add your OPENROUTER_API_KEY
npx playwright install chromium   # REQUIRED: install the browser binary (one time)
```
> Node.js 18+ must be on PATH (the server runs via `npx`).
>
> **Do not skip the `playwright install` step.** Without the Chromium binary the
> agent's first `browser_navigate` call hangs silently at "Extracting…" — the
> server is waiting on a browser that never launches. The CLI now prints each
> tool call and times out with guidance if this happens.
>
> To watch the browser work the first time, run non-headless:
> `PLAYWRIGHT_HEADLESS=0 python run_extraction.py`
> (PowerShell: `$env:PLAYWRIGHT_HEADLESS=0; python run_extraction.py`)

**Run (CLI):**
```bash
python run_extraction.py
python run_extraction.py "https://books.toscrape.com/catalogue/page-2.html"
```

**What the code does:**
1. `playwright_mcp.py` launches `@playwright/mcp` (headless, isolated profile)
   and exposes its ~24 `browser_*` tools.
2. `create_agent(llm, tools, response_format=CatalogSnapshot)` builds an agent
   whose **final answer must be valid JSON** matching the schema.
3. The agent calls `browser_navigate` then `browser_snapshot`, reads the
   snapshot (an accessibility tree — cheap, text-based, model-friendly), and
   emits the records. The parsed object comes back under
   `result["structured_response"]`.

Why snapshot, not screenshot? The **accessibility snapshot is text**, so the
model extracts data deterministically and cheaply. Screenshots are for visual
verification, not data extraction.

## Expected Output
```json
{
  "source_url": "https://books.toscrape.com/",
  "product_count": 20,
  "products": [
    {"title": "A Light in the Attic", "price": 51.77, "availability": "In stock", "rating": "Three"},
    {"title": "Tipping the Velvet",    "price": 53.74, "availability": "In stock", "rating": "One"}
  ],
  "notes": "Pagination present; only page 1 captured."
}
```
The CLI prints this JSON and a count. (Products vary with the live page.)

## UI
```bash
streamlit run app.py
```
Enter a URL, click **Extract**, and the app shows the records as a sortable
table with a **Download CSV** button, plus the raw JSON and the agent's tool
calls.

## Ethics / safety note
Only extract from sites you are allowed to. Respect `robots.txt` and terms of
service. The default target exists for exactly this kind of practice.

## Key Takeaway
Pairing the Playwright MCP server with a **typed `response_format`** converts
open-ended browsing into a reliable ETL step: navigate → snapshot → typed
records. The MCP server owns the messy browser automation; your agent owns the
schema. That separation is what makes browser extraction production-usable.

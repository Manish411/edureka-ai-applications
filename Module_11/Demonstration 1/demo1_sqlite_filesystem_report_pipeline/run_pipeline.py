from __future__ import annotations

import argparse
import asyncio
import os
import sys

from dotenv import load_dotenv

from llm import active_provider, build_llm
from mcp_servers import DATA_DIR, DB_PATH, build_client

load_dotenv()

DEFAULT_TASK = (
    "You are a data analyst for the ShopEase online store. Using the SQLite "
    "tools, query the database to find: (1) total revenue per product category, "
    "(2) the single top-selling product by units sold, and (3) the number of "
    "orders per city. Then write a clean Markdown report titled "
    "'ShopEase Sales Report' summarising these findings into a file named "
    "'shopease_sales_report.md' using the filesystem tools. Include a short "
    "insight sentence at the end. Confirm when the file is written."
)

SYSTEM_PROMPT = (
    "You are a careful analytics agent. The SQLite tools operate on the ShopEase "
    "database; revenue = SUM(orders.qty * products.price) via a JOIN on "
    "product_id. The filesystem tools are sandboxed to a single reports folder, "
    "so write files using a bare filename (no directory prefix). Always verify a "
    "write succeeded before reporting completion."
)


async def run(task: str) -> None:
    if not os.path.exists(DB_PATH):
        sys.exit("Database not found. Run `python seed_data.py` first.")

    print(f"LLM provider : {active_provider()}")
    print(f"Database     : {DB_PATH}")
    print(f"Reports dir  : {DATA_DIR}\n")

    client = build_client()
    tools = await client.get_tools()
    print(f"Loaded {len(tools)} MCP tools across 2 servers:")
    print("  " + ", ".join(t.name for t in tools) + "\n")

    # On Groq free tier (8,000 TPM limit), trim to the core pipeline tools so
    # tool-schema overhead stays well under the per-minute token cap.
    if active_provider().startswith("Groq"):
        core_names = {
            "list_tables",
            "describe_table",
            "read_query",
            "write_file",
            "read_file",
            "list_directory",
        }
        tools = [t for t in tools if t.name in core_names]
        print(f"Groq TPM optimization: exposing {len(tools)} core tools:")
        print("  " + ", ".join(t.name for t in tools) + "\n")

    # create_agent is the LangChain 1.x prebuilt ReAct-style agent (LangGraph).
    from langchain.agents import create_agent

    agent = create_agent(build_llm(), tools, system_prompt=SYSTEM_PROMPT)

    print("Running the pipeline (this may take a few LLM turns)...\n")
    result = await agent.ainvoke({"messages": [{"role": "user", "content": task}]})

    final = result["messages"][-1]
    print("=" * 70)
    print("AGENT FINAL MESSAGE")
    print("=" * 70)
    print(getattr(final, "content", final))

    report = os.path.join(DATA_DIR, "shopease_sales_report.md")
    if os.path.exists(report):
        print("\n" + "=" * 70)
        print(f"REPORT WRITTEN -> {report}")
        print("=" * 70)
        with open(report, encoding="utf-8") as fh:
            print(fh.read())


def main() -> None:
    parser = argparse.ArgumentParser(description="ShopEase MCP report pipeline")
    parser.add_argument("task", nargs="?", default=DEFAULT_TASK,
                        help="Natural-language task for the agent")
    args = parser.parse_args()
    asyncio.run(run(args.task))


if __name__ == "__main__":
    main()

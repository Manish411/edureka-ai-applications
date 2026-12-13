import os
from dotenv import load_dotenv
load_dotenv()

import sqlite3
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_groq import ChatGroq

# ---- Tool 1: list all tables in the database ----
@tool
def sql_db_list_tables() -> str:
    """Returns a comma-separated list of tables in the database."""
    con = sqlite3.connect("Chinook.db")
    cursor = con.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall() if not row[0].startswith("sqlite_")]
    con.close()
    return ", ".join(tables)

# ---- Tool 2: look at a table's structure ----
@tool
def sql_db_schema(table_names: str) -> str:
    """Given a comma-separated list of table names, returns their schema and a few sample rows."""
    con = sqlite3.connect("Chinook.db")
    cursor = con.cursor()
    results = []
    for table in table_names.split(","):
        table = table.strip()
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?;", (table,))
        row = cursor.fetchone()
        if row:
            results.append(row[0])
    con.close()
    return "\n\n".join(results)

# ---- Tool 3: run a SQL query ----
@tool
def sql_db_query(query: str) -> str:
    """Runs a SQL query against the database and returns the result. If it fails, returns the error so it can be fixed."""
    con = sqlite3.connect("Chinook.db")
    try:
        cursor = con.cursor()
        cursor.execute(query)
        result = cursor.fetchall()
        return str(result)
    except Exception as e:
        return f"Error: {e}"
    finally:
        con.close()

tools = [sql_db_list_tables, sql_db_schema, sql_db_query]

# ---- Build the agent ----
system_prompt = """
You are an agent designed to interact with a SQL database.
Given an input question, create a syntactically correct sqlite query to run,
then look at the results and return the answer. Always limit your query to
at most 5 results unless the user asks for more.

You MUST look at the tables in the database first, then check the schema of
the relevant tables, before writing a query.

DO NOT make any INSERT, UPDATE, DELETE, or DROP statements.
"""

agent = create_agent(
    model=ChatGroq(model=os.getenv("MODEL_NAME", 'qwen/qwen3.8-27b')),
    tools=tools,
    system_prompt=system_prompt,
)

# ---- Ask it something ----
question = "Which genre on average has the longest tracks?"

for step in agent.stream(
    {"messages": [{"role": "user", "content": question}]},
    stream_mode="values",
):
    step["messages"][-1].pretty_print()
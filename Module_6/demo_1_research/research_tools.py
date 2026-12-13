import os
import ast
import operator
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_groq import ChatGroq

load_dotenv()


@tool
def lookup_online_sources(search_terms: str) -> str:
    """Search the web. Provide one search_terms string."""
    response = requests.get(
        "https://www.bing.com/search",
        params={"q": search_terms, "format": "rss"},
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=15,
    )
    response.raise_for_status()
    items = ET.fromstring(response.content).findall(".//item")[:5]
    if not items:
        return "No web results found."
    return "\n\n".join(
        f"Title: {item.findtext('title', '')}\nSnippet: {item.findtext('description', '')}\nURL: {item.findtext('link', '')}"
        for item in items
    )


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self.skip += 1
    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self.skip:
            self.skip -= 1
    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data.strip())


@tool
def open_file(path: str) -> str:
    """Read a public web page URL returned by lookup_online_sources; path must be an HTTPS URL."""
    parsed = urlparse(path)
    if parsed.scheme != "https" or not parsed.netloc:
        return "Only public HTTPS web pages can be opened."
    response = requests.get(path, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    response.raise_for_status()
    parser = _TextExtractor()
    parser.feed(response.text)
    return " ".join(parser.parts)[:6000]


@tool
def calculate(expression: str) -> str:
    """Calculate an arithmetic expression such as 125000000 * 0.02."""
    operations = {
        ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }
    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent is too large for this demo")
            return operations[type(node.op)](left, right)
        raise ValueError("Only basic arithmetic is allowed")
    try:
        return str(evaluate(ast.parse(expression, mode="eval")))
    except Exception as exc:
        return f"Calculation error: {exc}"


def build_agent():
    return create_agent(
        model=ChatGroq(model=os.getenv("MODEL_NAME", "openai/gpt-oss-120b")),
        tools=[lookup_online_sources, open_file, calculate],
        system_prompt=(
            "You are a research assistant. Use lookup_online_sources with search_terms to find current facts. "
            "If a search result has a useful URL, you may call open_file with that HTTPS URL as path. "
            "For arithmetic, call calculate with the expression string, for example {\"expression\": \"125000000 * 0.02\"}. "
            "Then explain the result and cite the search result URLs in plain text."
        ),
    )

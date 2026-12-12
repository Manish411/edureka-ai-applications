"""Tool registry for the structured Research Assistant."""

from src.tools.calculator import calculate
from src.tools.web_search import read_webpage, search_web

RESEARCH_TOOLS = [search_web, read_webpage, calculate]

__all__ = ["RESEARCH_TOOLS", "search_web", "read_webpage", "calculate"]

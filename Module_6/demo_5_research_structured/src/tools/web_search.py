"""Web search and safe HTTPS webpage reading tools."""

from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlparse

import requests
from langchain.tools import tool

_HEADERS = {"User-Agent": "Mozilla/5.0"}
_MAX_PAGE_CHARS = 6000


class _VisibleTextParser(HTMLParser):
    """Minimal HTML-to-text extractor that ignores scripts and stylesheets."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if self._skip_depth == 0 and text:
            self.parts.append(text)

    def get_text(self) -> str:
        return " ".join(self.parts)


def _request_timeout() -> int:
    return int(os.getenv("REQUEST_TIMEOUT_SECONDS", "15"))


def _max_results() -> int:
    return int(os.getenv("MAX_SEARCH_RESULTS", "5"))


def parse_bing_rss(xml_bytes: bytes, limit: int = 5) -> str:
    """Parse Bing RSS XML payload into readable search result blocks."""
    items = ET.fromstring(xml_bytes).findall(".//item")[:limit]
    if not items:
        return "No web results found."
    return "\n\n".join(
        f"Title: {item.findtext('title', '')}\n"
        f"Snippet: {item.findtext('description', '')}\n"
        f"URL: {item.findtext('link', '')}"
        for item in items
    )


def extract_visible_text(html: str, max_chars: int = _MAX_PAGE_CHARS) -> str:
    """Strip scripts/styles and return visible webpage text up to `max_chars`."""
    parser = _VisibleTextParser()
    parser.feed(html)
    return parser.get_text()[:max_chars]


@tool
def search_web(search_terms: str) -> str:
    """Search the public web via Bing RSS and return top titles, snippets, and URLs."""
    try:
        response = requests.get(
            "https://www.bing.com/search",
            params={"q": search_terms, "format": "rss"},
            headers=_HEADERS,
            timeout=_request_timeout(),
        )
        response.raise_for_status()
        return parse_bing_rss(response.content, limit=_max_results())
    except Exception as exc:
        return f"Search failed: {exc}"


@tool
def read_webpage(url: str) -> str:
    """Fetch a public HTTPS webpage returned by search_web and extract readable text."""
    parsed = urlparse(url.strip())
    if parsed.scheme != "https" or not parsed.netloc:
        return "Rejected: only public HTTPS URLs can be opened."
    try:
        response = requests.get(url.strip(), headers=_HEADERS, timeout=_request_timeout())
        response.raise_for_status()
        return extract_visible_text(response.text)
    except Exception as exc:
        return f"Could not read webpage: {exc}"

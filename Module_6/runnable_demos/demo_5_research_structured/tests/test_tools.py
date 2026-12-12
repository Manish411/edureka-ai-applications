"""Unit tests for tools and trace extraction (no live network/LLM calls required)."""

from types import SimpleNamespace

from src.agent.research_agent import extract_tool_trace
from src.tools.calculator import calculate, safe_evaluate
from src.tools.web_search import extract_visible_text, parse_bing_rss, read_webpage


def test_safe_evaluate_basic_math():
    assert safe_evaluate("122950000 * 0.02") == 2459000.0
    assert safe_evaluate("(10 + 5) / 3") == 5.0
    assert safe_evaluate("-4 ** 2") == -16


def test_calculate_blocks_unsafe_code_execution():
    result = calculate.invoke({"expression": "__import__('os').system('echo hi')"})
    assert result.startswith("Calculation error:")


def test_calculate_blocks_huge_exponents():
    result = calculate.invoke({"expression": "2 ** 100"})
    assert result.startswith("Calculation error:")


def test_read_webpage_rejects_non_https():
    assert "only public HTTPS" in read_webpage.invoke({"url": "http://example.com"})
    assert "only public HTTPS" in read_webpage.invoke({"url": "file:///etc/passwd"})


def test_parse_bing_rss_formats_results():
    sample_xml = b"""<?xml version="1.0" encoding="utf-8"?>
    <rss version="2.0"><channel>
      <item>
        <title>Japan Demographics</title>
        <description>Estimated 122.95 million in 2026.</description>
        <link>https://example.org/japan</link>
      </item>
    </channel></rss>"""
    parsed = parse_bing_rss(sample_xml, limit=5)
    assert "Title: Japan Demographics" in parsed
    assert "https://example.org/japan" in parsed


def test_extract_visible_text_strips_scripts():
    html = "<html><head><script>secret()</script><style>body{}</style></head><body><p>Hello World</p></body></html>"
    assert extract_visible_text(html) == "Hello World"


def test_extract_tool_trace_pairs_calls_and_outputs():
    ai_msg = SimpleNamespace(
        tool_calls=[{"id": "call_1", "name": "calculate", "args": {"expression": "2 + 2"}}],
    )
    tool_msg = SimpleNamespace(tool_call_id="call_1", content="4")
    trace = extract_tool_trace([ai_msg, tool_msg])
    assert trace == [{"tool": "calculate", "args": {"expression": "2 + 2"}, "output_preview": "4"}]

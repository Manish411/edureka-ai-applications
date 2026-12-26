from mcp.server.fastmcp import FastMCP

# The server's name is what shows up in Claude Desktop / the Inspector
mcp = FastMCP("First Custom Server")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b


@mcp.tool()
def word_count(text: str) -> int:
    """Count the number of words in any given text."""
    return len(text.split())


@mcp.tool()
def reverse_text(text: str) -> str:
    """Reverse any given string of text."""
    return text[::-1]


@mcp.resource("resource://server-info")
def server_info() -> str:
    """Basic info about this MCP server."""
    return "First Custom Server — exposes add, word_count, and reverse_text tools."


if __name__ == "__main__":
    mcp.run()
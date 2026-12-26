import re
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

mcp = FastMCP("Permission-Checked File Server")

# In a real system this would come from a config file, database, or env var —
# kept simple here so the demo stays dynamic and self-contained.
ALLOWED_DIRECTORIES = {"reports", "public_data"}
BLOCKED_PATTERNS = [r"\.\.", r"^/", r"^[A-Za-z]:\\"]  # blocks path traversal, absolute paths


def validate_path(directory: str, filename: str) -> None:
    """Raise a clear error if the request violates any permission or safety rule."""
    if directory not in ALLOWED_DIRECTORIES:
        raise ToolError(
            f"Access denied: '{directory}' is not an allowed directory. "
            f"Allowed: {sorted(ALLOWED_DIRECTORIES)}"
        )

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, filename):
            raise ToolError(f"Rejected filename '{filename}': looks like a path traversal attempt.")

    if not re.match(r"^[\w\-. ]+$", filename):
        raise ToolError(f"Rejected filename '{filename}': contains disallowed characters.")

    if len(filename) > 100:
        raise ToolError("Rejected filename: exceeds 100 character limit.")


@mcp.tool()
def read_file(directory: str, filename: str) -> str:
    """Read a file from an explicitly allowed directory, with full input validation."""
    validate_path(directory, filename)

    # Simulated file store, since this demo has no real filesystem dependency
    fake_files = {
        ("reports", "q3_summary.txt"): "Q3 revenue grew 12% year over year.",
        ("public_data", "readme.txt"): "This dataset is refreshed nightly at 2am UTC.",
    }

    content = fake_files.get((directory, filename))
    if content is None:
        raise ToolError(f"File '{filename}' not found in '{directory}'.")

    return content


@mcp.tool()
def list_allowed_directories() -> list[str]:
    """List which directories this server is permitted to read from."""
    return sorted(ALLOWED_DIRECTORIES)


if __name__ == "__main__":
    mcp.run()
import logging
import sys
from mcp.server.fastmcp import FastMCP

# CRITICAL for stdio servers: never use print() for debugging.
# stdout is reserved for JSON-RPC protocol messages — anything else
# printed there will corrupt the message stream. Log to stderr instead.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("debug_demo")

mcp = FastMCP("Debuggable Server")


@mcp.tool()
def calculate_average(numbers: list[float]) -> float:
    """Calculate the average of any list of numbers."""
    logger.info(f"calculate_average called with: {numbers}")

    if not numbers:
        logger.warning("Received an empty list — cannot divide by zero.")
        raise ValueError("Cannot calculate the average of an empty list.")

    result = sum(numbers) / len(numbers)
    logger.info(f"Result: {result}")
    return result


@mcp.tool()
def apply_discount(price: float, discount_percent: float) -> float:
    """Apply a percentage discount to a price. Intentionally has a subtle bug to find."""
    logger.info(f"apply_discount called with price={price}, discount_percent={discount_percent}")

    # BUG (intentional, for the debugging exercise): treats discount_percent
    # as already a decimal instead of dividing by 100 — e.g. 20 becomes a
    # 2000% discount instead of 20%.
    result = price - (price * (discount_percent / 100))
    logger.info(f"Result: {result}")
    return result


if __name__ == "__main__":
    logger.info("Debuggable Server starting up...")
    mcp.run()
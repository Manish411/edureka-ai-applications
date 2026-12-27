import logging
import sys
from typing import Any

import NseKit
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

# Always log to stderr in stdio MCP servers so stdout stays pure JSON-RPC.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("nse_mcp_server")

mcp = FastMCP("NSE India Live MCP Server")
_nse = NseKit.Nse()

_QUOTE_FIELDS = [
    "Symbol",
    "CompanyName",
    "Index",
    "Open",
    "DayHigh",
    "DayLow",
    "PreviousClose",
    "LastTradedPrice",
    "Change",
    "PercentChange",
    "VWAP",
    "TotalTradedVolume",
    "52WeekHigh",
    "52WeekLow",
]


def _clean_symbol(symbol: str) -> str:
    cleaned = symbol.strip().upper()
    if not cleaned or not cleaned.replace("-", "").replace("&", "").isalnum():
        raise ToolError(f"Invalid NSE symbol: '{symbol}'. Use e.g. RELIANCE, TCS, INFY.")
    return cleaned


def _df_to_records(obj: Any, limit: int = 10) -> list[dict[str, Any]]:
    if obj is None:
        return []
    if hasattr(obj, "head") and hasattr(obj, "to_dict"):
        return obj.head(limit).fillna("").to_dict(orient="records")
    if isinstance(obj, list):
        return obj[:limit]
    if isinstance(obj, dict):
        return [obj]
    return [{"value": str(obj)}]


def _fetch_quote_dict(symbol: str) -> dict[str, Any]:
    sym = _clean_symbol(symbol)
    logger.info("Fetching live NSE quote for %s", sym)
    raw = _nse.cm_live_equity_info(sym)
    if not raw or not isinstance(raw, dict):
        raise ToolError(f"No live NSE data found for symbol '{sym}'.")
    return {k: raw[k] for k in _QUOTE_FIELDS if k in raw}


@mcp.resource("nse://stock/{symbol}")
def stock_resource(symbol: str) -> str:
    """Read-only live NSE quote resource for any stock symbol (e.g. nse://stock/RELIANCE)."""
    q = _fetch_quote_dict(symbol)
    return (
        f"{q.get('CompanyName', symbol)} ({q.get('Symbol', symbol)})\n"
        f"LTP: ₹{q.get('LastTradedPrice')} | Change: {q.get('Change')} ({q.get('PercentChange')}%)\n"
        f"Open: ₹{q.get('Open')} | High: ₹{q.get('DayHigh')} | Low: ₹{q.get('DayLow')} | "
        f"Prev Close: ₹{q.get('PreviousClose')}"
    )


@mcp.tool()
def get_market_status() -> dict[str, Any]:
    """Check whether the NSE Capital Market is currently open or closed, plus summary status."""
    logger.info("Fetching NSE market status")
    is_open_raw = _nse.nse_is_market_open("Capital Market")
    status_data = _nse.nse_market_status("Market Status")
    segments = _df_to_records(status_data, limit=6)
    cm_status = next(
        (s.get("marketStatus") for s in segments if str(s.get("market", "")).lower() == "capital market"),
        str(is_open_raw),
    )
    return {
        "capital_market_open": str(cm_status).strip().lower() == "open",
        "capital_market_status": cm_status,
        "segments": segments,
    }


@mcp.tool()
def get_stock_quote(symbol: str) -> dict[str, Any]:
    """Get live NSE equity quote (price, day high/low, change, volume) for a symbol like RELIANCE, TCS, or INFY."""
    return _fetch_quote_dict(symbol)


@mcp.tool()
def compare_stocks(symbol_a: str, symbol_b: str) -> dict[str, Any]:
    """Compare live NSE quotes side by side for two stock symbols (e.g. RELIANCE and TCS)."""
    return {
        "stock_a": _fetch_quote_dict(symbol_a),
        "stock_b": _fetch_quote_dict(symbol_b),
    }


@mcp.tool()
def get_index_snapshot(index_name: str = "NIFTY 50") -> dict[str, Any]:
    """Get live snapshot for an NSE index such as 'NIFTY 50', 'NIFTY BANK', or 'NIFTY IT'."""
    target = index_name.strip().upper()
    logger.info("Fetching NSE index snapshot for %s", target)
    df = _nse.index_live_all_indices_data()
    if df is None or getattr(df, "empty", True):
        raise ToolError("Unable to fetch NSE indices data right now.")

    records = _df_to_records(df, limit=150)
    for row in records:
        values_upper = {str(v).strip().upper() for v in row.values()}
        if target in values_upper:
            return {"index": target, "data": row}

    available = [r.get("index") or r.get("INDEX") or r.get("indexSymbol") for r in records[:10]]
    raise ToolError(f"Index '{index_name}' not found. Sample indices: {[a for a in available if a]}")


@mcp.tool()
def get_fii_dii_activity() -> list[dict[str, Any]]:
    """Get the latest Foreign (FII) and Domestic (DII) institutional buying and selling activity on NSE."""
    logger.info("Fetching latest FII/DII activity")
    df = _nse.cm_eod_fii_dii_activity("All")
    records = _df_to_records(df, limit=6)
    if not records:
        raise ToolError("FII/DII activity data is currently unavailable.")
    return records


if __name__ == "__main__":
    logger.info("Starting NSE India Live MCP Server...")
    mcp.run()

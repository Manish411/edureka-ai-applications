import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Live Weather Resource Server")


@mcp.resource("weather://{city}")
def get_live_weather(city: str) -> str:
    """Live current weather for any city — a real, dynamic resource endpoint."""
    geo = httpx.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=10,
    ).json()

    if not geo.get("results"):
        return f"No location found for '{city}'."

    loc = geo["results"][0]
    lat, lon = loc["latitude"], loc["longitude"]
    resolved_name = f"{loc['name']}, {loc.get('country', '')}"

    weather = httpx.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "current_weather": True},
        timeout=10,
    ).json()

    current = weather["current_weather"]
    return (
        f"Current weather in {resolved_name}: "
        f"{current['temperature']}°C, wind {current['windspeed']} km/h "
        f"(as of {current['time']})"
    )


@mcp.tool()
def compare_weather(city_a: str, city_b: str) -> str:
    """Compare live current weather between any two cities."""
    return f"{get_live_weather(city_a)}\n{get_live_weather(city_b)}"


if __name__ == "__main__":
    mcp.run()
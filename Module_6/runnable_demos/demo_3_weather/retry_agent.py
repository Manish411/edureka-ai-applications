import os
import warnings
warnings.filterwarnings("ignore")

from dotenv import load_dotenv
load_dotenv()

import random
import requests
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain.agents.middleware import ToolRetryMiddleware


@tool
def get_weather(city: str) -> str:
    """Get the current real weather for any city in the world. This service is sometimes unstable."""

    if random.random() < 0.5:
        raise Exception("Weather service temporarily unavailable (simulated failure)")

    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=10,
    ).json()

    if not geo.get("results"):
        return f"Could not find a location named '{city}'."

    location = geo["results"][0]
    lat, lon = location["latitude"], location["longitude"]
    resolved_name = f"{location['name']}, {location.get('country', '')}"

    weather = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "current_weather": True},
        timeout=10,
    ).json()

    current = weather["current_weather"]
    return f"Current weather in {resolved_name}: {current['temperature']}°C, wind speed {current['windspeed']} km/h."


tools = [get_weather]

retry_middleware = ToolRetryMiddleware(
    max_retries=3,
    backoff_factor=2.0,
    initial_delay=1.0,
    on_failure="continue",   # was "return_message" — deprecated, "continue" is current
)

agent = create_agent(
    model=ChatGroq(model=os.getenv("MODEL_NAME", 'qwen/qwen3.8-27b')),
    tools=tools,
    system_prompt="You are a helpful weather assistant.",
    middleware=[retry_middleware],
)


print("Weather Assistant (type 'quit' to exit)\n")

while True:
    question = input("Ask about the weather: ").strip()

    if question.lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    if not question:
        continue

    print(f"\nQuestion: {question}\n")
    print("Working on it (the weather tool may fail and retry a few times)...\n")

    try:
        result = agent.invoke({"messages": [{"role": "user", "content": question}]})
        print("="*60)
        print("FINAL ANSWER")
        print("="*60)
        print(result["messages"][-1].content)
        print("="*60 + "\n")
    except Exception as e:
        print(f"Something went wrong: {e}\n")
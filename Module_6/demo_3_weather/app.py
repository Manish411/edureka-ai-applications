import os
import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from dotenv import load_dotenv
load_dotenv()

import random
import requests
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain.agents.middleware import ToolRetryMiddleware

st.set_page_config(page_title="Fault-Tolerant Weather Agent")
st.title("Fault-Tolerant Weather Agent")
st.caption("Real live weather for any city - watch the retry middleware recover from simulated failures.")

fail_rate = st.slider("Simulated failure rate", 0.0, 1.0, 0.5, 0.1)
city = st.text_input("Ask about the weather in any city:", placeholder="e.g. Nairobi, Sao Paulo, Reykjavik")

if st.button("Ask", type="primary") and city:

    attempt_log = []  # plain list, not session_state - safe across threads

    @tool
    def get_weather(city_name: str) -> str:
        """Get the current real weather for any city in the world. This service is sometimes unstable."""
        if random.random() < fail_rate:
            attempt_log.append(f"Attempt failed for '{city_name}'")
            raise Exception("Weather service temporarily unavailable (simulated failure)")

        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city_name, "count": 1},
            timeout=10,
        ).json()

        if not geo.get("results"):
            attempt_log.append(f"Attempt succeeded, but '{city_name}' not found")
            return f"Could not find a location named '{city_name}'."

        location = geo["results"][0]
        lat, lon = location["latitude"], location["longitude"]
        resolved_name = f"{location['name']}, {location.get('country', '')}"

        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": lat, "longitude": lon, "current_weather": True},
            timeout=10,
        ).json()

        current = weather["current_weather"]
        attempt_log.append(f"Attempt succeeded for '{city_name}'")
        return f"Current weather in {resolved_name}: {current['temperature']}°C, wind speed {current['windspeed']} km/h."

    retry_middleware = ToolRetryMiddleware(
        max_retries=3,
        backoff_factor=2.0,
        initial_delay=1.0,
        on_failure="continue",   # was "return_message" - deprecated, "continue" is current
    )

    agent = create_agent(
        model=ChatGroq(model=os.getenv("MODEL_NAME", 'qwen/qwen3.8-27b')),
        tools=[get_weather],
        system_prompt="You are a helpful weather assistant.",
        middleware=[retry_middleware],
    )

    try:
        with st.spinner("Working on it - the tool may fail and retry..."):
            result = agent.invoke({
                "messages": [{"role": "user", "content": f"What's the weather like in {city}?"}]
            })
            answer = result["messages"][-1].content

        st.markdown("### Attempt Log")
        if attempt_log:
            for entry in attempt_log:
                st.write(entry)
        else:
            st.write("(no attempts logged this run)")

        st.markdown("### Final Answer")
        st.write(answer)

    except Exception as e:
        st.error(f"Something went wrong: {e}")
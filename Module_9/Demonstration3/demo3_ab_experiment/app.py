import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from langsmith import Client

from dataset import DATASET_NAME, EXAMPLES, ensure_dataset
from demo3_ab_test import QUALITY_KEYS, QUALITY_TOLERANCE, _quality, run_arm
from shopease_llm import langsmith_configured
from strategies import STRATEGIES

load_dotenv()

st.set_page_config(page_title="ShopEase — A/B Experiment", page_icon="⚖️", layout="wide")
st.title("⚖️ ShopEase — A/B testing two agent strategies")

with st.sidebar:
    st.header("Experiment")
    st.write(f"**Dataset:** `{DATASET_NAME}`")
    st.write(f"**Examples:** {len(EXAMPLES)}")
    st.write("**Arms:** " + ", ".join(STRATEGIES))
    repetitions = st.slider("Repetitions per example", 1, 3, 1,
                            help="More repetitions = less variance, more cost.")
    st.divider()
    if st.button("Create / verify dataset"):
        try:
            ensure_dataset(Client())
            st.success("Dataset ready.")
        except Exception as exc:
            st.error(f"Could not reach LangSmith: {exc}")

st.caption("Arm A stuffs the policy and order table into one prompt. "
           "Arm B fetches both with tools. Same dataset, same evaluators.")

if st.button("▶ Run A/B experiment", type="primary"):
    use_ls = langsmith_configured()
    client = Client() if use_ls else None
    if use_ls:
        try:
            ensure_dataset(client)
        except Exception as exc:
            st.error(f"Dataset setup failed: {exc}")
            st.stop()
    else:
        st.info("No LANGSMITH_API_KEY configured — running A/B arms locally with Groq.")

    arms = []
    for name in STRATEGIES:
        with st.spinner(f"Running arm '{name}'…"):
            try:
                arms.append(run_arm(name, client, repetitions, local=not use_ls))
            except Exception as exc:
                st.error(f"Arm '{name}' failed: {exc}")
    if len(arms) == 2:
        st.session_state.arms = arms

arms = st.session_state.get("arms", [])
if len(arms) == 2:
    a, b = arms
    left, right = st.columns(2)
    for col, arm in ((left, a), (right, b)):
        with col:
            st.subheader(arm["name"])
            for key in QUALITY_KEYS:
                if key in arm["scores"]:
                    st.metric(key.replace("_", " "), arm["scores"][key])
            st.metric("avg latency (s)", arm["scores"].get("avg_latency_s", "—"))
            st.metric("avg model calls", arm["scores"].get("avg_model_calls", "—"))
            if arm.get("url"):
                st.link_button("Open in LangSmith ↗", arm["url"])
            else:
                st.caption("Local run — set LANGSMITH_API_KEY in `.env` to publish to LangSmith.")

    st.divider()
    st.subheader("Side by side")
    keys = [k for k in QUALITY_KEYS + ["avg_latency_s", "avg_model_calls"]
            if k in a["scores"] and k in b["scores"]]
    st.dataframe(
        pd.DataFrame([{"metric": k, a["name"]: a["scores"][k], b["name"]: b["scores"][k],
                       "delta": round(b["scores"][k] - a["scores"][k], 3)} for k in keys]),
        use_container_width=True, hide_index=True,
    )

    qa, qb = _quality(a["scores"]), _quality(b["scores"])
    ca = a["scores"].get("avg_model_calls", 1)
    cb = b["scores"].get("avg_model_calls", 1)

    if qb > qa + QUALITY_TOLERANCE:
        st.success(f"Ship **{b['name']}** — materially higher quality ({qb} vs {qa}).")
    elif qa > qb + QUALITY_TOLERANCE:
        st.success(f"Ship **{a['name']}** — materially higher quality ({qa} vs {qb}).")
    else:
        cheaper = a["name"] if ca <= cb else b["name"]
        st.info(f"Quality is a tie ({qa} vs {qb}). Ship **{cheaper}** — the cheaper arm.")

    st.caption("Small sample. Raise repetitions before treating a narrow gap as real.")

    for arm in arms:
        with st.expander(f"Per-example results — {arm['name']}"):
            st.dataframe(arm["df"], use_container_width=True)

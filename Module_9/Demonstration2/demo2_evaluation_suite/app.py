import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from langsmith import Client

from dataset import DATASET_NAME, EXAMPLES, ensure_dataset
from demo2_evaluate import METRIC_KEYS, run_experiment
from policy_agent import PROMPTS
from shopease_llm import langsmith_configured

load_dotenv()

st.set_page_config(page_title="ShopEase — Evaluation Suite", page_icon="🧪", layout="wide")
st.title("🧪 ShopEase Policy Agent — automated evaluation")

with st.sidebar:
    st.header("Dataset")
    st.write(f"**Name:** `{DATASET_NAME}`")
    golden = sum(e["metadata"]["difficulty"] == "golden" for e in EXAMPLES)
    st.write(f"**Examples:** {len(EXAMPLES)}  ({golden} golden, {len(EXAMPLES) - golden} edge)")
    if st.button("Create / verify dataset"):
        try:
            ensure_dataset(Client())
            st.success("Dataset ready in LangSmith.")
        except Exception as exc:
            st.error(f"Could not reach LangSmith: {exc}")

    st.divider()
    st.header("Run")
    versions = st.multiselect("Prompt versions to evaluate", list(PROMPTS),
                              default=list(PROMPTS))

tab_run, tab_data, tab_prompts = st.tabs(["Results", "Dataset", "Prompts"])

with tab_data:
    st.dataframe(
        pd.DataFrame([
            {"question": e["inputs"]["question"],
             "verdict": e["outputs"]["verdict"],
             "rule": e["outputs"]["rule"],
             "difficulty": e["metadata"]["difficulty"]}
            for e in EXAMPLES
        ]),
        use_container_width=True, hide_index=True,
    )

with tab_prompts:
    for name, text in PROMPTS.items():
        with st.expander(name, expanded=False):
            st.code(text, language="text")

with tab_run:
    st.caption("Each run calls the model once per example, plus one judge call "
               "per example. Ten examples ≈ 20 model calls per version.")

    if st.button("▶ Run evaluation", type="primary", disabled=not versions):
        use_ls = langsmith_configured()
        client = Client() if use_ls else None
        if use_ls:
            try:
                ensure_dataset(client)
            except Exception as exc:
                st.error(f"Dataset setup failed: {exc}")
                st.stop()
        else:
            st.info("No LANGSMITH_API_KEY configured — running evaluation locally with Groq.")

        results = []
        for version in versions:
            with st.spinner(f"Evaluating {version}…"):
                try:
                    results.append(run_experiment(version, client, local=not use_ls))
                except Exception as exc:
                    st.error(f"{version} failed: {exc}")

        if results:
            st.session_state.results = results

    for result in st.session_state.get("results", []):
        st.subheader(result["version"])
        cols = st.columns(len(METRIC_KEYS))
        for col, key in zip(cols, METRIC_KEYS):
            col.metric(key.replace("_", " "), result["scores"].get(key, "—"))
        if result.get("url"):
            st.link_button("Open experiment in LangSmith ↗", result["url"])
        else:
            st.caption("Local run — set LANGSMITH_API_KEY in `.env` to publish experiments to LangSmith.")
        with st.expander("Per-example results"):
            st.dataframe(result["df"], use_container_width=True)

    results = st.session_state.get("results", [])
    if len(results) >= 2:
        st.divider()
        st.subheader("Regression report")
        base, candidate = results[0], results[1]
        rows = []
        for key in METRIC_KEYS:
            before, after = base["scores"].get(key), candidate["scores"].get(key)
            if before is None or after is None:
                continue
            rows.append({"metric": key, base["version"]: before,
                         candidate["version"]: after,
                         "delta": round(after - before, 3)})
        table = pd.DataFrame(rows)
        st.dataframe(table, use_container_width=True, hide_index=True)

        regressed = table[table["delta"] < 0]["metric"].tolist() if len(table) else []
        if regressed:
            st.error(f"Regressions in: {', '.join(regressed)} — do not ship.")
        else:
            st.success("No regressions — every metric held or improved.")

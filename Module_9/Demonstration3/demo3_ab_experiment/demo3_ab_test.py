import argparse

import pandas as pd
from dotenv import load_dotenv
from langsmith import Client, evaluate

from dataset import DATASET_NAME, EXAMPLES, ensure_dataset
from evaluators import (ALL_EVALUATORS, avg_latency, avg_model_calls,
                        pass_rate)
from shopease_llm import langsmith_configured
from strategies import STRATEGIES

load_dotenv()

QUALITY_KEYS = ["correctness", "cites_a_rule", "no_unauthorised_promise",
                "within_length_budget"]
SUMMARY_KEYS = ["verdict_pass_rate", "avg_latency_s", "avg_model_calls"]

QUALITY_TOLERANCE = 0.02


def run_arm_local(name: str, repetitions: int) -> dict:
    """Run one A/B arm locally over EXAMPLES when no LANGSMITH_API_KEY is set."""
    print(f"\n{'=' * 78}\nArm (LOCAL MODE): {name}\n{'=' * 78}")
    target = STRATEGIES[name]()
    rows, outputs_list, refs_list = [], [], []
    for rep in range(1, repetitions + 1):
        for idx, ex in enumerate(EXAMPLES, start=1):
            print(f"  [rep {rep} | {idx}/{len(EXAMPLES)}] {ex['inputs']['question'][:55]}...", flush=True)
            out = target(ex["inputs"])
            ref = ex["outputs"]
            outputs_list.append(out)
            refs_list.append(ref)
            row = {
                "rep": rep,
                "example": idx,
                "question": ex["inputs"]["question"],
                "expected_verdict": ref["verdict"],
                "answer": out.get("answer", ""),
                "outputs.latency_s": out.get("latency_s"),
                "outputs.model_calls": out.get("model_calls"),
            }
            for ev in ALL_EVALUATORS:
                res = ev(inputs=ex["inputs"], outputs=out, reference_outputs=ref)
                row[f"feedback.{res['key']}"] = res["score"]
                if res["key"] == "correctness":
                    row["judge_comment"] = res.get("comment", "")
            rows.append(row)

    df = pd.DataFrame(rows)
    scores = {}
    for key in QUALITY_KEYS:
        col = f"feedback.{key}"
        if col in df.columns:
            series = df[col].dropna()
            if len(series):
                scores[key] = round(float(series.mean()), 3)
    scores["verdict_pass_rate"] = round(float(pass_rate(outputs_list, refs_list)["score"]), 3)
    scores["avg_latency_s"] = round(float(avg_latency(outputs_list)["score"]), 3)
    scores["avg_model_calls"] = round(float(avg_model_calls(outputs_list)["score"]), 3)

    print(f"Experiment: local-{name}")
    for key, value in scores.items():
        print(f"  {key:<26} {value}")

    return {
        "name": name,
        "scores": scores,
        "experiment": f"local-{name}",
        "url": None,
        "df": df,
    }


def run_arm(
    name: str,
    client: Client | None = None,
    repetitions: int = 1,
    local: bool = False,
) -> dict:
    """Run one arm of the experiment over the shared dataset."""
    if local or client is None or not langsmith_configured():
        return run_arm_local(name, repetitions)

    print(f"\n{'=' * 78}\nArm: {name}\n{'=' * 78}")

    results = evaluate(
        STRATEGIES[name](),
        data=DATASET_NAME,
        evaluators=ALL_EVALUATORS,
        summary_evaluators=[pass_rate, avg_latency, avg_model_calls],
        experiment_prefix=f"shopease-ab-{name}",
        metadata={"strategy": name, "module": "09", "experiment": "agent-strategy-ab"},
        num_repetitions=repetitions,
        max_concurrency=4,
        client=client,
    )
    results.wait()

    df = results.to_pandas()
    scores = {}
    for key in QUALITY_KEYS:
        matches = [c for c in df.columns if c == key or c.endswith(f".{key}")]
        if matches:
            series = df[matches[0]].dropna()
            if len(series):
                scores[key] = round(float(series.mean()), 3)

    # Latency and call count come straight off the arm's own outputs.
    for column, key in (("outputs.latency_s", "avg_latency_s"),
                        ("outputs.model_calls", "avg_model_calls")):
        if column in df.columns:
            scores[key] = round(float(df[column].dropna().mean()), 3)

    print(f"Experiment: {results.experiment_name}")
    print(f"URL       : {results.url}")
    for key, value in scores.items():
        print(f"  {key:<26} {value}")

    return {"name": name, "scores": scores,
            "experiment": results.experiment_name, "url": results.url, "df": df}


def decide(arms: list) -> None:
    """Print the comparison table and a shipping recommendation (Topic 10)."""
    a, b = arms[0], arms[1]
    keys = [k for k in QUALITY_KEYS + ["avg_latency_s", "avg_model_calls"]
            if k in a["scores"] and k in b["scores"]]

    print(f"\n{'=' * 78}\nA/B RESULT\n{'=' * 78}")
    print(f"{'metric':<28}{a['name']:>16}{b['name']:>16}{'delta':>12}")
    print("-" * 78)
    for key in keys:
        delta = round(b["scores"][key] - a["scores"][key], 3)
        print(f"{key:<28}{a['scores'][key]:>16}{b['scores'][key]:>16}{delta:>+12}")
    print("-" * 78)

    quality_a = _quality(a["scores"])
    quality_b = _quality(b["scores"])
    cost_a = a["scores"].get("avg_model_calls", 1)
    cost_b = b["scores"].get("avg_model_calls", 1)

    print(f"\nComposite quality — {a['name']}: {quality_a}   {b['name']}: {quality_b}")
    print(f"Cost per answer   — {a['name']}: {cost_a} calls   {b['name']}: {cost_b} calls")

    if quality_b > quality_a + QUALITY_TOLERANCE:
        winner, reason = b["name"], "materially higher quality"
    elif quality_a > quality_b + QUALITY_TOLERANCE:
        winner, reason = a["name"], "materially higher quality"
    else:
        winner = a["name"] if cost_a <= cost_b else b["name"]
        reason = "quality is a statistical tie, so the cheaper arm wins"

    print(f"\n➡  Recommend shipping: {winner}  ({reason}).")
    print("   Sample size here is small — rerun with --repetitions 3 before "
          "treating a narrow gap as real.")


def _quality(scores: dict) -> float:
    values = [scores[k] for k in QUALITY_KEYS if k in scores]
    return round(sum(values) / len(values), 3) if values else 0.0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repetitions", type=int, default=1,
                        help="run each example N times to reduce variance")
    parser.add_argument("--local", action="store_true",
                        help="run locally without LangSmith API")
    args = parser.parse_args()

    use_local = args.local or not langsmith_configured()
    client = None
    if use_local:
        print("! Running in LOCAL A/B mode (set a valid LANGSMITH_API_KEY in .env to upload to LangSmith).")
    else:
        client = Client()
        ensure_dataset(client)

    arms = [run_arm(name, client, args.repetitions, local=use_local) for name in STRATEGIES]
    decide(arms)

    if not use_local:
        print("\nIn LangSmith, open the dataset and tick both experiments to diff "
              "them example by example, or filter runs by metadata.strategy.")


if __name__ == "__main__":
    main()

import argparse

import pandas as pd
from dotenv import load_dotenv
from langsmith import Client, evaluate

from dataset import DATASET_NAME, EXAMPLES, ensure_dataset
from evaluators import ALL_EVALUATORS, pass_rate
from policy_agent import PROMPTS, make_target
from shopease_llm import langsmith_configured

load_dotenv()

METRIC_KEYS = ["correctness", "cites_a_rule", "within_length_budget",
               "no_unauthorised_promise"]


def mean_scores(df) -> dict:
    """Average each evaluator's score out of the experiment dataframe.

    to_pandas() names feedback columns 'feedback.<key>'; match defensively so
    the report still works if that prefix ever changes.
    """
    scores = {}
    for key in METRIC_KEYS:
        matches = [c for c in df.columns if c == key or c.endswith(f".{key}")]
        if matches:
            series = df[matches[0]].dropna()
            if len(series):
                scores[key] = round(float(series.mean()), 3)
    return scores


def run_experiment_local(version: str) -> dict:
    """Fallback local evaluation over EXAMPLES when no LANGSMITH_API_KEY is set."""
    print(f"\n{'=' * 78}\nEvaluating prompt version (LOCAL MODE): {version}\n{'=' * 78}")
    target = make_target(version)
    rows, outputs_list, refs_list = [], [], []
    for idx, ex in enumerate(EXAMPLES, start=1):
        print(f"  [{idx}/{len(EXAMPLES)}] {ex['inputs']['question'][:60]}...", flush=True)
        out = target(ex["inputs"])
        ref = ex["outputs"]
        outputs_list.append(out)
        refs_list.append(ref)
        row = {
            "example": idx,
            "question": ex["inputs"]["question"],
            "expected_verdict": ref["verdict"],
            "answer": out.get("answer", ""),
        }
        for ev in ALL_EVALUATORS:
            res = ev(inputs=ex["inputs"], outputs=out, reference_outputs=ref)
            row[f"feedback.{res['key']}"] = res["score"]
            if res["key"] == "correctness":
                row["judge_comment"] = res.get("comment", "")
        rows.append(row)

    df = pd.DataFrame(rows)
    scores = mean_scores(df)
    pr = pass_rate(outputs_list, refs_list)
    scores[pr["key"]] = round(float(pr["score"]), 3)

    print(f"\nExperiment: local-{version}")
    for key, value in scores.items():
        print(f"  {key:<26} {value}")

    return {
        "version": version,
        "scores": scores,
        "experiment": f"local-{version}",
        "url": None,
        "df": df,
    }


def run_experiment(version: str, client: Client | None = None, local: bool = False) -> dict:
    """Evaluate one prompt version against the whole dataset."""
    if local or client is None or not langsmith_configured():
        return run_experiment_local(version)

    print(f"\n{'=' * 78}\nEvaluating prompt version: {version}\n{'=' * 78}")

    results = evaluate(
        make_target(version),
        data=DATASET_NAME,
        evaluators=ALL_EVALUATORS,
        summary_evaluators=[pass_rate],
        experiment_prefix=f"shopease-policy-{version}",
        metadata={"prompt_version": version, "module": "09"},
        max_concurrency=4,
        client=client,
    )
    results.wait()

    df = results.to_pandas()
    scores = mean_scores(df)

    print(f"\nExperiment: {results.experiment_name}")
    print(f"URL       : {results.url}")
    for key, value in scores.items():
        print(f"  {key:<26} {value}")

    return {"version": version, "scores": scores,
            "experiment": results.experiment_name, "url": results.url, "df": df}


def compare(runs: list) -> None:
    """Print the regression table: v2 minus v1, metric by metric (Topic 9)."""
    if len(runs) < 2:
        return

    base, candidate = runs[0], runs[1]
    print(f"\n{'=' * 78}\nREGRESSION REPORT — {candidate['version']} vs {base['version']}\n{'=' * 78}")
    print(f"{'metric':<28}{base['version']:>14}{candidate['version']:>16}{'delta':>10}")
    print("-" * 78)

    regressions = []
    for key in METRIC_KEYS:
        before = base["scores"].get(key)
        after = candidate["scores"].get(key)
        if before is None or after is None:
            continue
        delta = round(after - before, 3)
        flag = "  ⬅ REGRESSION" if delta < -0.001 else ""
        print(f"{key:<28}{before:>14}{after:>16}{delta:>+10}{flag}")
        if delta < -0.001:
            regressions.append(key)

    print("-" * 78)
    if regressions:
        print(f"❌ {len(regressions)} metric(s) regressed: {', '.join(regressions)}")
        print("   Do not ship this prompt version.")
    else:
        print("✅ No regressions — every metric held or improved.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", choices=list(PROMPTS), help="evaluate one version only")
    parser.add_argument("--local", action="store_true", help="run locally without LangSmith API")
    args = parser.parse_args()

    use_local = args.local or not langsmith_configured()
    client = None
    if use_local:
        print("! Running in LOCAL evaluation mode (set a valid LANGSMITH_API_KEY in .env to upload to LangSmith).")
    else:
        client = Client()
        ensure_dataset(client)

    versions = [args.only] if args.only else list(PROMPTS)
    runs = [run_experiment(v, client, local=use_local) for v in versions]
    compare(runs)

    if not use_local:
        print("\nCompare the experiments visually: open the dataset in LangSmith and "
              "tick both experiments to get a per-example diff.")


if __name__ == "__main__":
    main()

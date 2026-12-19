import warnings
warnings.filterwarnings("ignore")

from dotenv import load_dotenv
load_dotenv()

import os
import sys
import time
import uuid
import json
import sqlite3
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

DB_PATH = "checkpoints.sqlite"
THREAD_FILE = "thread_id.txt"


class TaskState(TypedDict):
    task_name: str
    steps: list[str]
    current_step: int
    steps_completed: list[str]


def show_progress(label: str, duration: float = 1.5):
    """Animated spinner so it's visible that real work is happening, not just a silent pause."""
    spinner = "|/-\\"
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        sys.stdout.write(f"\r  {spinner[i % len(spinner)]} {label}...")
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write("\r" + " " * (len(label) + 15) + "\r")


def run_step(state: TaskState) -> dict:
    idx = state["current_step"]
    step_name = state["steps"][idx]
    show_progress(f"Running step {idx + 1}/{len(state['steps'])}: {step_name}")
    return {
        "steps_completed": state["steps_completed"] + [step_name],
        "current_step": idx + 1,
    }


def route_next(state: TaskState) -> str:
    return "continue" if state["current_step"] < len(state["steps"]) else "done"


builder = StateGraph(TaskState)
builder.add_node("run_step", run_step)
builder.add_edge(START, "run_step")
builder.add_conditional_edges("run_step", route_next, {"continue": "run_step", "done": END})

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
graph = builder.compile(checkpointer=SqliteSaver(conn))


def print_bar(done: int, total: int):
    width = 30
    filled = int(width * done / total)
    bar = "█" * filled + "░" * (width - filled)
    pct = int(100 * done / total)
    print(f"  [{bar}] {pct}%  ({done}/{total} steps)")


def start_new_run():
    task_name = input("Task name: ").strip()
    if not task_name:
        print("Task name can't be empty.")
        return

    raw_steps = input("Steps, comma-separated (any number): ").strip()
    steps = [s.strip() for s in raw_steps.split(",") if s.strip()]
    if not steps:
        print("You need at least one step.")
        return

    crash_after = input(
        f"Simulate a crash after which step? {steps} (or press Enter for no crash): "
    ).strip()

    thread_id = str(uuid.uuid4())
    with open(THREAD_FILE, "w") as f:
        json.dump({"thread_id": thread_id, "task_name": task_name}, f)

    config = {"configurable": {"thread_id": thread_id}}
    initial_state = {
        "task_name": task_name,
        "steps": steps,
        "current_step": 0,
        "steps_completed": [],
    }

    print(f"\nStarting '{task_name}' (thread_id={thread_id})\n")

    for update in graph.stream(initial_state, config, stream_mode="updates"):
        completed = update["run_step"]["steps_completed"][-1]
        done_count = len(update["run_step"]["steps_completed"])
        print(f"✅ Checkpoint saved after: {completed}")
        print_bar(done_count, len(steps))

        if crash_after and completed == crash_after:
            print(f"\n💥 Simulating a crash right after '{completed}'!\n")
            sys.exit(1)

    print(f"\nTask '{task_name}' finished with no crash. Steps done: {steps}")


def resume_run():
    if not os.path.exists(THREAD_FILE):
        print("No previous run found. Run with 'start' first.")
        return

    with open(THREAD_FILE) as f:
        saved = json.load(f)

    thread_id = saved["thread_id"]
    config = {"configurable": {"thread_id": thread_id}}

    print(f"\nResuming '{saved['task_name']}' (thread_id={thread_id})\n")

    state = graph.get_state(config)
    already_done = state.values["steps_completed"]
    total_steps = len(state.values["steps"])
    print(f"Recovered from SQLite — already completed: {already_done}")
    print_bar(len(already_done), total_steps)
    print()

    for update in graph.stream(None, config, stream_mode="updates"):
        completed = update["run_step"]["steps_completed"][-1]
        done_count = len(update["run_step"]["steps_completed"])
        print(f"✅ Checkpoint saved after: {completed}")
        print_bar(done_count, total_steps)

    final_state = graph.get_state(config)
    print(f"\nAll steps completed: {final_state.values['steps_completed']}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "start"
    if mode == "start":
        start_new_run()
    elif mode == "resume":
        resume_run()
    else:
        print("Usage: python sqlite_checkpoint.py [start|resume]")
import argparse
import os
from typing import Optional
import yaml
import questionary
from agent_cost_check.profile import (
    TaskProfile, TaskType, ItemSize, Complexity, Frequency
)
from agent_cost_check.token_counter import count_tokens
from agent_cost_check.estimator import call_estimator
from agent_cost_check.validator import validate_and_retry
from agent_cost_check.renderer import render_report


def check_api_key() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Error: ANTHROPIC_API_KEY environment variable not set.")


def load_profile_from_yaml(path: str) -> dict:
    with open(path) as f:
        return yaml.safe_load(f) or {}


def save_profile_to_yaml(profile: TaskProfile, path: str) -> None:
    if os.path.exists(path):
        answer = questionary.confirm(f"File {path} exists. Overwrite?").ask()
        if not answer:
            return
    data = {
        k: (v.value if hasattr(v, "value") else v)
        for k, v in profile.model_dump().items()
        if v is not None
    }
    with open(path, "w") as f:
        yaml.dump(data, f, default_flow_style=False)


def _prompt_missing(field: str, existing: dict):
    """Return {field: value} for a single missing field. Skip if already present."""
    if field in existing and existing[field] is not None:
        return {}
    prompts = {
        "task_name": lambda: questionary.text("Task name:").ask(),
        "task_type": lambda: questionary.select(
            "Task type:", choices=[t.value for t in TaskType]
        ).ask(),
        "items_per_run": lambda: int(questionary.text("Items per run:").ask()),
        "decision_complexity": lambda: questionary.select(
            "Decision complexity:", choices=[c.value for c in Complexity]
        ).ask(),
        "run_frequency": lambda: questionary.select(
            "Run frequency:", choices=[f.value for f in Frequency]
        ).ask(),
        "events_per_month": lambda: int(questionary.text("Events per month:").ask()),
        "expected_output": lambda: questionary.text("Expected output description:").ask(),
        "human_time_per_run_minutes": lambda: float(
            questionary.text("Human time per run (minutes):").ask()
        ),
        "labor_cost_per_hour": lambda: float(
            questionary.text("Labor cost per hour (USD):").ask()
        ),
    }
    if field in prompts:
        return {field: prompts[field]()}
    return {}


def collect_profile(existing: dict) -> TaskProfile:
    data = dict(existing)

    for field in [
        "task_name", "task_type", "items_per_run", "decision_complexity",
        "run_frequency", "expected_output", "human_time_per_run_minutes",
        "labor_cost_per_hour",
    ]:
        data.update(_prompt_missing(field, data))

    # Token estimation source
    has_sample = data.get("sample_input")
    has_size = data.get("avg_item_size")

    if not has_sample and not has_size:
        choice = questionary.select(
            "To estimate token usage, provide:",
            choices=["Paste sample input", "Choose input size (small/medium/large)"],
        ).ask()
        if choice == "Paste sample input":
            data["sample_input"] = questionary.text("Paste a sample input:").ask()
        else:
            data["avg_item_size"] = questionary.select(
                "Average item size:", choices=[s.value for s in ItemSize]
            ).ask()

    # Conditional: events_per_month
    if data.get("run_frequency") == "per_event" and not data.get("events_per_month"):
        data.update(_prompt_missing("events_per_month", {}))

    return TaskProfile(**data)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="agent-cost-check",
        description="Estimate if an AI agent is worth building for your task.",
    )
    parser.add_argument("--profile", metavar="FILE", help="Load task profile from YAML file")
    parser.add_argument(
        "--save",
        nargs="?",
        const="agent-cost-profile.yaml",
        metavar="FILE",
        help="Save completed profile to YAML (default: agent-cost-profile.yaml)",
    )
    args = parser.parse_args()

    check_api_key()

    existing = {}
    if args.profile:
        existing = load_profile_from_yaml(args.profile)

    profile = collect_profile(existing)

    if args.save:
        save_profile_to_yaml(profile, args.save)

    token_count = count_tokens(profile.sample_input)
    raw_json = call_estimator(profile, token_count)
    estimate = validate_and_retry(raw_json, profile, token_count)
    render_report(profile, estimate)


if __name__ == "__main__":
    main()

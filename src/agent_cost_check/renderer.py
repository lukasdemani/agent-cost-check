from typing import Optional
from rich.console import Console
from rich.table import Table
from rich import box
from agent_cost_check.profile import TaskProfile, Frequency
from agent_cost_check.validator import EstimateResponse

_ICON_MAP = {
    ("AI Agent", False): "✗",
    ("Traditional script", False): "⚠",
    ("Manual", False): "✗",
}


def get_verdict_icon(approach_name: str, recommended: bool) -> str:
    if recommended:
        return "✓"
    return _ICON_MAP.get((approach_name, False), "✗")


def compute_runs_per_month(frequency: Frequency, events_per_month: Optional[int]) -> Optional[int]:
    if frequency == Frequency.once:
        return None
    if frequency == Frequency.daily:
        return 30
    if frequency == Frequency.hourly:
        return 720
    if frequency == Frequency.per_event:
        return events_per_month
    return None


def compute_monthly_projection(
    agent_cost_per_run: float,
    human_time_minutes: float,
    labor_cost_per_hour: float,
    runs_per_month: int,
) -> dict:
    agent_cost = agent_cost_per_run * runs_per_month
    human_cost = (human_time_minutes / 60) * labor_cost_per_hour * runs_per_month
    savings = human_cost - agent_cost
    return {"agent_cost": agent_cost, "human_cost": human_cost, "savings": savings}


def render_report(profile: TaskProfile, estimate: EstimateResponse) -> None:
    console = Console()
    console.print()
    console.rule(f"[bold]AGENT COST ESTIMATE — {profile.task_name}[/bold]")
    console.print()

    table = Table(box=box.SIMPLE_HEAVY, show_header=True, header_style="bold")
    table.add_column("Approach", style="cyan")
    table.add_column("Cost/run", justify="right")
    table.add_column("Time/run", justify="right")
    table.add_column("Manual effort saved", justify="center")
    table.add_column("Verdict")

    agent_cost_per_run = 0.0
    for approach in estimate.approaches:
        icon = get_verdict_icon(approach.name, approach.recommended)
        verdict = f"{icon} {approach.verdict_label}"
        effort = (
            "—"
            if approach.name == "Manual"
            else f"{profile.human_time_per_run_minutes} min/run"
        )
        time_str = (
            f"~{int(approach.time_per_run_seconds)}s"
            if approach.time_per_run_seconds < 60
            else f"~{int(approach.time_per_run_seconds / 60)} min"
        )
        table.add_row(
            approach.name,
            f"~${approach.cost_per_run_usd:.2f}",
            time_str,
            effort,
            verdict,
        )
        if approach.name == "AI Agent":
            agent_cost_per_run = approach.cost_per_run_usd

    console.print(table)

    runs = compute_runs_per_month(profile.run_frequency, profile.events_per_month)
    if runs is not None:
        proj = compute_monthly_projection(
            agent_cost_per_run=agent_cost_per_run,
            human_time_minutes=profile.human_time_per_run_minutes,
            labor_cost_per_hour=profile.labor_cost_per_hour,
            runs_per_month=runs,
        )
        console.print(f"  Monthly projection ({runs} runs/month):")
        console.print(f"    Agent total cost:   ~${proj['agent_cost']:.2f}/month")
        console.print(f"    Human labor cost:   ~${proj['human_cost']:.2f}/month")
        console.print(f"    Estimated savings:  ~${proj['savings']:.2f}/month")
        console.print()

    console.print("  LLM reasoning:")
    console.print(f'  "{estimate.reasoning_summary}"')
    console.print()
    console.rule()
    console.print(
        "  [dim]Tip: save this profile → agent-cost-check --save task.yaml[/dim]"
    )
    console.print()

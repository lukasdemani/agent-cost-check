import pytest
from agent_cost_check.renderer import (
    render_report,
    compute_runs_per_month,
    compute_monthly_projection,
    get_verdict_icon,
)
from agent_cost_check.profile import TaskProfile, TaskType, ItemSize, Complexity, Frequency
from agent_cost_check.validator import EstimateResponse, ApproachResult


def sample_profile(**overrides):
    base = dict(
        task_name="Summarize tickets",
        task_type=TaskType.data_processing,
        items_per_run=20,
        avg_item_size=ItemSize.medium,
        decision_complexity=Complexity.medium,
        run_frequency=Frequency.daily,
        expected_output="summary",
        human_time_per_run_minutes=5,
        labor_cost_per_hour=50.0,
    )
    base.update(overrides)
    return TaskProfile(**base)


def sample_estimate():
    return EstimateResponse(
        approaches=[
            ApproachResult(name="AI Agent", cost_per_run_usd=0.04, time_per_run_seconds=30,
                           feasibility_notes="Good.", recommended=True, verdict_label="RECOMMENDED",
                           recommendation_reason="Best."),
            ApproachResult(name="Traditional script", cost_per_run_usd=0.0, time_per_run_seconds=2,
                           feasibility_notes="Limited.", recommended=False, verdict_label="Limited"),
            ApproachResult(name="Manual", cost_per_run_usd=28.0, time_per_run_seconds=600,
                           feasibility_notes="Slow.", recommended=False, verdict_label="Not scalable"),
        ],
        reasoning_summary="Agent is best.",
    )


def test_runs_per_month_daily():
    assert compute_runs_per_month(Frequency.daily, None) == 30


def test_runs_per_month_hourly():
    assert compute_runs_per_month(Frequency.hourly, None) == 720


def test_runs_per_month_per_event():
    assert compute_runs_per_month(Frequency.per_event, 150) == 150


def test_runs_per_month_once():
    assert compute_runs_per_month(Frequency.once, None) is None


def test_monthly_projection_formula():
    proj = compute_monthly_projection(
        agent_cost_per_run=0.04,
        human_time_minutes=5,
        labor_cost_per_hour=50.0,
        runs_per_month=30,
    )
    assert proj["agent_cost"] == pytest.approx(1.20, rel=0.01)
    assert proj["human_cost"] == pytest.approx(125.0, rel=0.01)
    assert proj["savings"] == pytest.approx(123.80, rel=0.01)


def test_verdict_icon_recommended():
    assert get_verdict_icon("AI Agent", recommended=True) == "✓"
    assert get_verdict_icon("Traditional script", recommended=True) == "✓"
    assert get_verdict_icon("Manual", recommended=True) == "✓"


def test_verdict_icon_not_recommended():
    assert get_verdict_icon("AI Agent", recommended=False) == "✗"
    assert get_verdict_icon("Traditional script", recommended=False) == "⚠"
    assert get_verdict_icon("Manual", recommended=False) == "✗"


def test_render_report_outputs_task_name(capsys):
    render_report(sample_profile(), sample_estimate())
    captured = capsys.readouterr()
    assert "Summarize tickets" in captured.out


def test_render_report_skips_projection_for_once(capsys):
    profile = sample_profile(run_frequency=Frequency.once)
    render_report(profile, sample_estimate())
    captured = capsys.readouterr()
    assert "Monthly projection" not in captured.out


def test_render_report_includes_reasoning(capsys):
    render_report(sample_profile(), sample_estimate())
    captured = capsys.readouterr()
    assert "Agent is best." in captured.out

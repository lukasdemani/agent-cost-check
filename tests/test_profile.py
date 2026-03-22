import pytest
from pydantic import ValidationError
from agent_cost_check.profile import TaskProfile, TaskType, ItemSize, Complexity, Frequency


def minimal_profile(**overrides):
    base = dict(
        task_name="Summarize tickets",
        task_type=TaskType.data_processing,
        items_per_run=20,
        avg_item_size=ItemSize.medium,
        decision_complexity=Complexity.medium,
        run_frequency=Frequency.daily,
        expected_output="3-sentence summary",
        human_time_per_run_minutes=5,
        labor_cost_per_hour=50.0,
    )
    base.update(overrides)
    return base


def test_valid_profile_with_avg_item_size():
    p = TaskProfile(**minimal_profile())
    assert p.task_name == "Summarize tickets"
    assert p.avg_item_size == ItemSize.medium


def test_valid_profile_with_sample_input():
    p = TaskProfile(**minimal_profile(sample_input="A customer wrote: my order is broken", avg_item_size=None))
    assert p.sample_input == "A customer wrote: my order is broken"
    assert p.avg_item_size is None


def test_valid_profile_with_both_token_estimation_sources():
    # Both fields provided — model stores both, precedence is handled downstream
    p = TaskProfile(**minimal_profile(sample_input="some text", avg_item_size=ItemSize.large))
    assert p.sample_input == "some text"
    assert p.avg_item_size == ItemSize.large


def test_missing_token_estimation_raises():
    with pytest.raises(ValidationError, match="sample_input or avg_item_size"):
        TaskProfile(**minimal_profile(avg_item_size=None))


def test_per_event_requires_events_per_month():
    with pytest.raises(ValidationError, match="events_per_month"):
        TaskProfile(**minimal_profile(run_frequency=Frequency.per_event))


def test_per_event_with_events_per_month_is_valid():
    p = TaskProfile(**minimal_profile(run_frequency=Frequency.per_event, events_per_month=100))
    assert p.events_per_month == 100


def test_labor_cost_required():
    data = minimal_profile()
    del data["labor_cost_per_hour"]
    with pytest.raises(ValidationError):
        TaskProfile(**data)


def test_items_per_run_must_be_positive():
    with pytest.raises(ValidationError):
        TaskProfile(**minimal_profile(items_per_run=0))


def test_items_per_run_must_not_be_negative():
    with pytest.raises(ValidationError):
        TaskProfile(**minimal_profile(items_per_run=-5))


def test_labor_cost_must_be_positive():
    with pytest.raises(ValidationError):
        TaskProfile(**minimal_profile(labor_cost_per_hour=0))


def test_human_time_must_be_positive():
    with pytest.raises(ValidationError):
        TaskProfile(**minimal_profile(human_time_per_run_minutes=0))

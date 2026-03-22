from unittest.mock import MagicMock
from agent_cost_check.estimator import call_estimator
from agent_cost_check.profile import TaskProfile, TaskType, ItemSize, Complexity, Frequency
from agent_cost_check.prompts import system_prompt


def sample_profile():
    return TaskProfile(
        task_name="Test task",
        task_type=TaskType.research,
        items_per_run=5,
        avg_item_size=ItemSize.small,
        decision_complexity=Complexity.low,
        run_frequency=Frequency.once,
        expected_output="A summary",
        human_time_per_run_minutes=10,
        labor_cost_per_hour=30.0,
    )


def test_calls_correct_model(mocker):
    mock_client = MagicMock()
    mock_client.messages.create.return_value = MagicMock(
        content=[MagicMock(text='{"approaches": []}')]
    )
    mocker.patch("agent_cost_check.estimator._get_client", return_value=mock_client)

    call_estimator(sample_profile(), token_count=None)

    call_kwargs = mock_client.messages.create.call_args.kwargs
    assert call_kwargs["model"] == "claude-haiku-4-5-20251001"


def test_returns_raw_text_string(mocker):
    mock_client = MagicMock()
    mock_client.messages.create.return_value = MagicMock(
        content=[MagicMock(text='{"raw": "json"}')]
    )
    mocker.patch("agent_cost_check.estimator._get_client", return_value=mock_client)

    result = call_estimator(sample_profile(), token_count=None)

    assert result == '{"raw": "json"}'


def test_uses_system_and_user_prompts(mocker):
    mock_client = MagicMock()
    mock_client.messages.create.return_value = MagicMock(
        content=[MagicMock(text="{}")]
    )
    mocker.patch("agent_cost_check.estimator._get_client", return_value=mock_client)

    call_estimator(sample_profile(), token_count=42)

    call_kwargs = mock_client.messages.create.call_args.kwargs
    assert call_kwargs["system"] == system_prompt()
    assert len(call_kwargs["messages"]) == 1
    assert call_kwargs["messages"][0]["role"] == "user"
    # User prompt must include token count
    assert "42" in call_kwargs["messages"][0]["content"]

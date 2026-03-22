import json
import pytest
from unittest.mock import MagicMock
from agent_cost_check.validator import validate_and_retry, EstimateResponse, ApproachResult
from agent_cost_check.profile import TaskProfile, TaskType, ItemSize, Complexity, Frequency


def sample_profile():
    return TaskProfile(
        task_name="Test",
        task_type=TaskType.data_processing,
        items_per_run=1,
        avg_item_size=ItemSize.small,
        decision_complexity=Complexity.low,
        run_frequency=Frequency.once,
        expected_output="output",
        human_time_per_run_minutes=1,
        labor_cost_per_hour=10.0,
    )


VALID_RESPONSE = {
    "approaches": [
        {"name": "AI Agent", "cost_per_run_usd": 0.04, "time_per_run_seconds": 30,
         "feasibility_notes": "Good fit.", "recommended": True,
         "verdict_label": "RECOMMENDED", "recommendation_reason": "Best option."},
        {"name": "Traditional script", "cost_per_run_usd": 0.0, "time_per_run_seconds": 2,
         "feasibility_notes": "Too rigid.", "recommended": False, "verdict_label": "Limited"},
        {"name": "Manual", "cost_per_run_usd": 5.0, "time_per_run_seconds": 600,
         "feasibility_notes": "Too slow.", "recommended": False, "verdict_label": "Not scalable"},
    ],
    "reasoning_summary": "Agent is best for this task.",
}


def test_valid_response_parses_correctly(mocker):
    mocker.patch("agent_cost_check.validator._retry_llm_call")  # should not be called
    result = validate_and_retry(json.dumps(VALID_RESPONSE), sample_profile(), token_count=None)
    assert isinstance(result, EstimateResponse)
    assert result.reasoning_summary == "Agent is best for this task."
    assert result.approaches[0].recommended is True


def test_exactly_one_recommended_required(mocker):
    bad = json.loads(json.dumps(VALID_RESPONSE))
    bad["approaches"][1]["recommended"] = True  # two recommended
    mock_retry = mocker.patch("agent_cost_check.validator._retry_llm_call",
                               return_value=json.dumps(VALID_RESPONSE))
    result = validate_and_retry(json.dumps(bad), sample_profile(), token_count=None)
    mock_retry.assert_called_once()
    assert isinstance(result, EstimateResponse)


def test_recommendation_reason_absent_on_false_triggers_retry(mocker):
    bad = json.loads(json.dumps(VALID_RESPONSE))
    bad["approaches"][1]["recommendation_reason"] = "oops"
    mock_retry = mocker.patch("agent_cost_check.validator._retry_llm_call",
                               return_value=json.dumps(VALID_RESPONSE))
    validate_and_retry(json.dumps(bad), sample_profile(), token_count=None)
    mock_retry.assert_called_once()


def test_wrong_array_length_triggers_retry(mocker):
    bad = json.loads(json.dumps(VALID_RESPONSE))
    bad["approaches"] = bad["approaches"][:2]  # only 2 entries
    mock_retry = mocker.patch("agent_cost_check.validator._retry_llm_call",
                               return_value=json.dumps(VALID_RESPONSE))
    validate_and_retry(json.dumps(bad), sample_profile(), token_count=None)
    mock_retry.assert_called_once()


def test_malformed_json_triggers_retry(mocker):
    mock_retry = mocker.patch("agent_cost_check.validator._retry_llm_call",
                               return_value=json.dumps(VALID_RESPONSE))
    result = validate_and_retry("not json at all", sample_profile(), token_count=None)
    mock_retry.assert_called_once()
    assert isinstance(result, EstimateResponse)


def test_second_failure_raises(mocker):
    mocker.patch("agent_cost_check.validator._retry_llm_call", return_value="still bad json")
    with pytest.raises(ValueError, match="LLM returned invalid response"):
        validate_and_retry("bad json", sample_profile(), token_count=None)

import os
import yaml
import pytest
from unittest.mock import MagicMock
from agent_cost_check.profile import TaskProfile, TaskType, ItemSize, Complexity, Frequency
from agent_cost_check.cli import load_profile_from_yaml, save_profile_to_yaml, check_api_key


def sample_profile_dict():
    return {
        "task_name": "Test task",
        "task_type": "data_processing",
        "items_per_run": 10,
        "avg_item_size": "medium",
        "decision_complexity": "low",
        "run_frequency": "daily",
        "expected_output": "A result",
        "human_time_per_run_minutes": 3,
        "labor_cost_per_hour": 25.0,
    }


def test_load_profile_from_yaml(tmp_path):
    f = tmp_path / "profile.yaml"
    f.write_text(yaml.dump(sample_profile_dict()))
    data = load_profile_from_yaml(str(f))
    assert data["task_name"] == "Test task"


def test_save_profile_to_yaml_creates_file(tmp_path):
    profile = TaskProfile(**sample_profile_dict())
    out = tmp_path / "out.yaml"
    save_profile_to_yaml(profile, str(out))
    assert out.exists()
    loaded = yaml.safe_load(out.read_text())
    assert loaded["task_name"] == "Test task"
    assert loaded["task_type"] == "data_processing"  # enum serialized as string value, not enum repr


def test_save_profile_prompts_on_overwrite(tmp_path, mocker):
    profile = TaskProfile(**sample_profile_dict())
    out = tmp_path / "out.yaml"
    out.write_text("existing")
    mocker.patch("questionary.confirm", return_value=MagicMock(ask=lambda: False))
    save_profile_to_yaml(profile, str(out))
    # File should not be overwritten since user said no
    assert out.read_text() == "existing"


def test_check_api_key_exits_when_missing(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(SystemExit):
        check_api_key()


def test_check_api_key_passes_when_set(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    check_api_key()  # should not raise

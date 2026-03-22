from agent_cost_check.prompts import system_prompt, build_user_prompt, build_retry_prompt
from agent_cost_check.profile import TaskProfile, TaskType, ItemSize, Complexity, Frequency


def sample_profile():
    return TaskProfile(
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


def test_system_prompt_mentions_three_approaches():
    prompt = system_prompt()
    assert "AI Agent" in prompt
    assert "Traditional script" in prompt
    assert "Manual" in prompt
    assert "JSON" in prompt


def test_user_prompt_contains_all_profile_fields():
    profile = sample_profile()
    prompt = build_user_prompt(profile, token_count=None)
    assert "Summarize tickets" in prompt
    assert "data_processing" in prompt
    assert "medium" in prompt
    assert "daily" in prompt
    assert "3-sentence summary" in prompt
    assert "50" in prompt  # labor_cost_per_hour
    assert "20" in prompt  # items_per_run
    assert "5" in prompt   # human_time_per_run_minutes


def test_user_prompt_includes_exact_token_count_when_provided():
    profile = sample_profile()
    prompt = build_user_prompt(profile, token_count=847)
    assert "847" in prompt


def test_user_prompt_uses_avg_item_size_when_no_token_count():
    profile = sample_profile()
    prompt = build_user_prompt(profile, token_count=None)
    assert "medium" in prompt
    assert "~3k tokens" in prompt


def test_retry_prompt_includes_schema_template():
    profile = sample_profile()
    prompt = build_retry_prompt(profile, token_count=None)
    assert "approaches" in prompt
    assert "cost_per_run_usd" in prompt
    assert "reasoning_summary" in prompt


def test_retry_prompt_includes_profile_data():
    profile = sample_profile()
    prompt = build_retry_prompt(profile, token_count=None)
    assert "Summarize tickets" in prompt


def test_retry_prompt_includes_retry_instruction():
    profile = sample_profile()
    prompt = build_retry_prompt(profile, token_count=None)
    assert "Return ONLY" in prompt or "only JSON" in prompt.lower()
    # Retry prompt must differ from user prompt
    assert build_retry_prompt(profile, token_count=None) != build_user_prompt(profile, token_count=None)

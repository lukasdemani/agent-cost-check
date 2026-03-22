from typing import Optional
from agent_cost_check.profile import TaskProfile, ItemSize

_ITEM_SIZE_TOKENS = {
    ItemSize.small: "~500 tokens",
    ItemSize.medium: "~3k tokens",
    ItemSize.large: "~10k tokens",
}

# recommendation_reason only appears on the recommended entry
_SCHEMA_TEMPLATE = """
{
  "approaches": [
    {
      "name": "AI Agent",
      "cost_per_run_usd": 0.00,
      "time_per_run_seconds": 0,
      "feasibility_notes": "...",
      "recommended": true,
      "verdict_label": "RECOMMENDED",
      "recommendation_reason": "..."
    },
    {
      "name": "Traditional script",
      "cost_per_run_usd": 0.00,
      "time_per_run_seconds": 0,
      "feasibility_notes": "...",
      "recommended": false,
      "verdict_label": "..."
    },
    {
      "name": "Manual",
      "cost_per_run_usd": 0.00,
      "time_per_run_seconds": 0,
      "feasibility_notes": "...",
      "recommended": false,
      "verdict_label": "..."
    }
  ],
  "reasoning_summary": "..."
}
"""


def system_prompt() -> str:
    return (
        "You are an expert AI cost estimator. Given a structured task profile, "
        "estimate the cost, time, and feasibility of three approaches:\n"
        "1. AI Agent\n"
        "2. Traditional script (deterministic code, no LLM)\n"
        "3. Manual human work\n\n"
        "Return ONLY valid JSON matching the schema provided. No prose outside the JSON block."
    )


def _token_description(profile: TaskProfile, token_count: Optional[int]) -> str:
    if token_count is not None:
        return f"{token_count} tokens per item (exact, from sample input)"
    size = profile.avg_item_size
    return f"{size.value} input size ({_ITEM_SIZE_TOKENS[size]} per item)"


def build_user_prompt(profile: TaskProfile, token_count: Optional[int]) -> str:
    token_desc = _token_description(profile, token_count)
    return (
        f"Task: {profile.task_name}\n"
        f"Type: {profile.task_type.value}\n"
        f"Decision complexity: {profile.decision_complexity.value}\n"
        f"Token size: {token_desc}\n"
        f"Items per run: {profile.items_per_run}\n"
        f"Run frequency: {profile.run_frequency.value}\n"
        f"Expected output: {profile.expected_output}\n"
        f"Human time per run: {profile.human_time_per_run_minutes} minutes\n"
        f"Labor cost: ${profile.labor_cost_per_hour}/hr\n\n"
        "Return a JSON object with the exact schema shown below. "
        "No prose outside the JSON.\n\n"
        f"Schema template:\n{_SCHEMA_TEMPLATE}"
    )


def build_retry_prompt(profile: TaskProfile, token_count: Optional[int]) -> str:
    base = build_user_prompt(profile, token_count)
    return (
        base
        + "\n\nIMPORTANT: Your previous response did not match the required schema. "
        "Return ONLY a valid JSON object. No text before or after the JSON. "
        "Match the schema template exactly."
    )

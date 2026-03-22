import os
from typing import Optional
import anthropic
from agent_cost_check.profile import TaskProfile
from agent_cost_check.prompts import system_prompt, build_user_prompt


def _get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("Error: ANTHROPIC_API_KEY environment variable not set.")
    return anthropic.Anthropic(api_key=api_key)


def call_estimator(profile: TaskProfile, token_count: Optional[int]) -> str:
    """Call claude-haiku with the task profile. Returns raw response text."""
    client = _get_client()
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=system_prompt(),
        messages=[{"role": "user", "content": build_user_prompt(profile, token_count)}],
    )
    return response.content[0].text

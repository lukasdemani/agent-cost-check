import os
from typing import Optional
import anthropic


def _get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("Error: ANTHROPIC_API_KEY environment variable not set.")
    return anthropic.Anthropic(api_key=api_key)


def count_tokens(sample_input: Optional[str]) -> Optional[int]:
    """Count tokens in sample_input using Anthropic token counting API.
    Returns None if sample_input is None (caller uses avg_item_size fallback).
    """
    if sample_input is None:
        return None
    client = _get_client()
    response = client.beta.messages.count_tokens(
        model="claude-haiku-4-5-20251001",
        messages=[{"role": "user", "content": sample_input}],
        betas=["token-counting-2024-11-01"],
    )
    return response.input_tokens

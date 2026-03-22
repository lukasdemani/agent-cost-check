import json
from typing import Optional
from pydantic import BaseModel, model_validator
from agent_cost_check.profile import TaskProfile


class ApproachResult(BaseModel):
    name: str
    cost_per_run_usd: float
    time_per_run_seconds: float
    feasibility_notes: str
    recommended: bool
    verdict_label: str
    recommendation_reason: Optional[str] = None

    @model_validator(mode="after")
    def check_recommendation_reason(self) -> "ApproachResult":
        if self.recommended and not self.recommendation_reason:
            raise ValueError("recommendation_reason required when recommended=True")
        if not self.recommended and self.recommendation_reason is not None:
            raise ValueError(
                "recommendation_reason must be absent when recommended=False"
            )
        return self


class EstimateResponse(BaseModel):
    approaches: list[ApproachResult]
    reasoning_summary: str

    @model_validator(mode="after")
    def check_approaches(self) -> "EstimateResponse":
        if len(self.approaches) != 3:
            raise ValueError(f"Expected 3 approaches, got {len(self.approaches)}")
        recommended_count = sum(1 for a in self.approaches if a.recommended)
        if recommended_count != 1:
            raise ValueError(
                f"Exactly 1 approach must be recommended, got {recommended_count}"
            )
        return self


def _parse(raw: str) -> EstimateResponse:
    data = json.loads(raw)
    return EstimateResponse(**data)


def _retry_llm_call(profile: TaskProfile, token_count: Optional[int]) -> str:
    from agent_cost_check.estimator import _get_client
    from agent_cost_check.prompts import system_prompt, build_retry_prompt

    client = _get_client()
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=system_prompt(),
        messages=[{"role": "user", "content": build_retry_prompt(profile, token_count)}],
    )
    return response.content[0].text


def validate_and_retry(
    raw_json: str,
    profile: TaskProfile,
    token_count: Optional[int],
) -> EstimateResponse:
    """Parse and validate LLM response. Retries once on failure using retry prompt."""
    try:
        return _parse(raw_json)
    except Exception:
        pass

    retry_raw = _retry_llm_call(profile, token_count)

    try:
        return _parse(retry_raw)
    except Exception as e:
        raise ValueError(
            f"LLM returned invalid response after retry. Raw output:\n{retry_raw}"
        ) from e

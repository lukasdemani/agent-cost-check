from enum import Enum
from typing import Optional
from pydantic import BaseModel, model_validator


class TaskType(str, Enum):
    data_processing = "data_processing"
    decision_making = "decision_making"
    code_generation = "code_generation"
    research = "research"
    communication = "communication"


class ItemSize(str, Enum):
    small = "small"
    medium = "medium"
    large = "large"


class Complexity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class Frequency(str, Enum):
    once = "once"
    daily = "daily"
    hourly = "hourly"
    per_event = "per_event"


class TaskProfile(BaseModel):
    task_name: str
    task_type: TaskType
    sample_input: Optional[str] = None
    items_per_run: int
    avg_item_size: Optional[ItemSize] = None
    decision_complexity: Complexity
    run_frequency: Frequency
    events_per_month: Optional[int] = None
    expected_output: str
    human_time_per_run_minutes: float
    labor_cost_per_hour: float

    @model_validator(mode="after")
    def check_token_estimation_source(self) -> "TaskProfile":
        if self.sample_input is None and self.avg_item_size is None:
            raise ValueError(
                "Provide sample_input or avg_item_size to estimate token usage"
            )
        return self

    @model_validator(mode="after")
    def check_events_per_month(self) -> "TaskProfile":
        if self.run_frequency == Frequency.per_event and self.events_per_month is None:
            raise ValueError(
                "events_per_month is required when run_frequency is per_event"
            )
        return self

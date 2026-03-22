from enum import Enum
from typing import Optional, Annotated
from pydantic import BaseModel, Field, model_validator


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
    items_per_run: Annotated[int, Field(gt=0)]
    avg_item_size: Optional[ItemSize] = None
    decision_complexity: Complexity
    run_frequency: Frequency
    events_per_month: Optional[Annotated[int, Field(gt=0)]] = None
    expected_output: str
    human_time_per_run_minutes: Annotated[float, Field(gt=0)]
    labor_cost_per_hour: Annotated[float, Field(gt=0)]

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

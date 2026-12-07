from pydantic import BaseModel, Field


class PipelineStageUpdate(BaseModel):
    stage_key: str = Field(min_length=2, max_length=50)
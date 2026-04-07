from datetime import datetime

from pydantic import BaseModel, Field


class SubmissionCreate(BaseModel):
    course_id: int
    project_title: str = Field(min_length=3, max_length=200)
    content_url: str = Field(min_length=8, max_length=500)
    notes: str | None = None


class SubmissionResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    project_title: str
    content_url: str
    notes: str | None = None
    status: str
    score: int | None = None
    created_at: datetime

    model_config = {'from_attributes': True}

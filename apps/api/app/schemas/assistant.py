from pydantic import BaseModel, Field


class AssistantRequest(BaseModel):
    session_id: int | None = None
    lesson_id: int | None = None
    lesson_topic: str = Field(min_length=2)
    question: str = Field(min_length=3)
    mode: str = Field(default='explain', pattern='^(doubt|explain|code|debug)$')
    code: str | None = None


class AssistantResponse(BaseModel):
    answer: str
    source: str
    session_id: int

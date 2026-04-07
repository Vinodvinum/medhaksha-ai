from pydantic import BaseModel, ConfigDict, Field


class CodeExecutionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    language: str = Field(pattern='^(python|sql)$')
    code: str = Field(min_length=1)
    exercise_id: str | None = None
    should_validate: bool = Field(default=False, alias='validate')
    expected_keywords: list[str] = Field(default_factory=list)


class CodeExecutionResponse(BaseModel):
    language: str
    output: str
    stdout: str | None = None
    stderr: str | None = None
    success: bool
    passed: bool | None = None
    feedback: str
    execution_type: str

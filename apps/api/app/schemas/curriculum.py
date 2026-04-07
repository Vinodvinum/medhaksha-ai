from datetime import datetime

from pydantic import BaseModel, Field


class CodeExample(BaseModel):
    language: str = Field(min_length=2, max_length=30)
    code: str = Field(min_length=1)


class ExerciseItem(BaseModel):
    question: str = Field(min_length=5)


class LessonContent(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    explanation: str = Field(min_length=20)
    code_examples: list[CodeExample] = Field(default_factory=list)
    exercises: list[ExerciseItem] = Field(default_factory=list)
    expected_output: str = Field(min_length=3)


class ProjectContent(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=20)
    deliverables: list[str] = Field(default_factory=list)


class ModuleContent(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    level: str = Field(min_length=2, max_length=30)
    mini_project: str = Field(min_length=10)
    lessons: list[LessonContent] = Field(default_factory=list)
    projects: list[ProjectContent] = Field(default_factory=list)


class TrackContent(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=20)
    modules: list[ModuleContent] = Field(min_length=1)
    capstone_projects: list[str] = Field(default_factory=list)


class CurriculumDocument(BaseModel):
    version: str = Field(min_length=1, max_length=50, pattern='^v?\\d+\\.\\d+\\.\\d+$')
    tracks: list[TrackContent] = Field(min_length=1)


class CurriculumImportRequest(BaseModel):
    path: str | None = None
    actor: str | None = None


class CurriculumRollbackRequest(BaseModel):
    version: str = Field(min_length=1, max_length=50)
    actor: str | None = None


class CurriculumImportResult(BaseModel):
    action: str
    version: str
    checksum: str
    courses: int
    modules: int
    lessons: int


class CurriculumVersionResponse(BaseModel):
    id: int
    version: str
    checksum: str
    is_active: bool
    created_at: datetime
    activated_at: datetime | None = None

    model_config = {'from_attributes': True}


class CurriculumImportLogResponse(BaseModel):
    id: int
    version_id: int | None
    action: str
    status: str
    actor: str | None
    message: str | None
    created_at: datetime

    model_config = {'from_attributes': True}

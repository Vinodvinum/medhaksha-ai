from datetime import datetime

from pydantic import BaseModel, Field


class CourseBase(BaseModel):
    slug: str = Field(min_length=2, max_length=100)
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=10)


class CourseCreate(CourseBase):
    pass


class CourseResponse(CourseBase):
    id: int
    created_at: datetime

    model_config = {'from_attributes': True}


class ModuleBase(BaseModel):
    course_id: int
    slug: str = Field(min_length=2, max_length=100)
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=10)
    order_index: int = 0


class ModuleCreate(ModuleBase):
    pass


class ModuleResponse(ModuleBase):
    id: int

    model_config = {'from_attributes': True}


class LessonBase(BaseModel):
    module_id: int
    slug: str = Field(min_length=2, max_length=120)
    title: str = Field(min_length=2, max_length=200)
    content_md: str = Field(min_length=20)
    explanation: str = Field(default='', min_length=0)
    code_examples: list[dict] = Field(default_factory=list)
    exercises: list[dict] = Field(default_factory=list)
    expected_output: str = Field(default='', min_length=0)
    lesson_type: str = 'tutorial'
    order_index: int = 0


class LessonCreate(LessonBase):
    pass


class LessonResponse(LessonBase):
    id: int

    model_config = {'from_attributes': True}

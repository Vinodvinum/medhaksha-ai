from pydantic import BaseModel


class LessonProgressUpdate(BaseModel):
    completed: bool = False
    percentage: int = 0
    last_position: str | None = None


class LessonProgressResponse(BaseModel):
    user_id: int
    lesson_id: int
    completed: bool
    percentage: int
    last_position: str | None = None

    model_config = {'from_attributes': True}


class ProgressSummaryResponse(BaseModel):
    completed_lessons: int
    average_completion_percentage: int

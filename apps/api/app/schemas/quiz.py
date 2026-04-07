from pydantic import BaseModel, Field


class QuizCreate(BaseModel):
    lesson_id: int
    title: str = Field(default='Lesson Quiz', min_length=3, max_length=200)


class QuizResponse(BaseModel):
    id: int
    lesson_id: int
    title: str

    model_config = {'from_attributes': True}


class QuestionCreate(BaseModel):
    quiz_id: int
    question_text: str = Field(min_length=10)
    options: list[str] = Field(min_length=2)
    correct_answer: str = Field(min_length=1)
    explanation: str = Field(default='', min_length=0)


class QuizQuestionResponse(BaseModel):
    id: int
    quiz_id: int
    lesson_id: int
    question_text: str
    options: list[str]
    explanation: str

class QuizSubmissionCreate(BaseModel):
    question_id: int
    answer: str = Field(min_length=1, max_length=200)


class QuizSubmissionResult(BaseModel):
    question_id: int
    user_id: int
    is_correct: bool
    submitted_answer: str
    correct_answer: str
    feedback: str

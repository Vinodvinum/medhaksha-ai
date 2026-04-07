from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.quiz import (
    QuestionCreate,
    QuizCreate,
    QuizQuestionResponse,
    QuizResponse,
    QuizSubmissionCreate,
    QuizSubmissionResult,
)
from app.services.quiz_service import create_question, create_quiz, list_questions_by_lesson, submit_quiz_answer

router = APIRouter()


@router.post('/', response_model=QuizResponse)
def create_quiz_route(
    payload: QuizCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QuizResponse:
    _ = current_user
    created = create_quiz(db, payload)
    return QuizResponse.model_validate(created)


@router.post('/questions', response_model=QuizQuestionResponse)
def create_question_route(
    payload: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QuizQuestionResponse:
    _ = current_user
    created = create_question(db, payload)
    return QuizQuestionResponse(
        id=created.id,
        quiz_id=created.quiz_id,
        lesson_id=created.quiz.lesson_id,
        question_text=created.question_text,
        options=created.options,
        explanation=created.explanation,
    )


@router.get('/lessons/{lesson_id}', response_model=list[QuizQuestionResponse])
def get_quizzes(lesson_id: int, db: Session = Depends(get_db)) -> list[QuizQuestionResponse]:
    rows = list_questions_by_lesson(db, lesson_id)
    return [
        QuizQuestionResponse(
            id=question.id,
            quiz_id=question.quiz_id,
            lesson_id=row_lesson_id,
            question_text=question.question_text,
            options=question.options,
            explanation=question.explanation,
        )
        for question, row_lesson_id in rows
    ]


@router.post('/submit', response_model=QuizSubmissionResult)
def submit_quiz(
    payload: QuizSubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QuizSubmissionResult:
    try:
        is_correct, feedback, correct_answer = submit_quiz_answer(db, current_user.id, payload.question_id, payload.answer)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error

    return QuizSubmissionResult(
        question_id=payload.question_id,
        user_id=current_user.id,
        is_correct=is_correct,
        submitted_answer=payload.answer,
        correct_answer=correct_answer,
        feedback=feedback,
    )

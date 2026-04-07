from sqlalchemy.orm import Session

from app.models.progress import UserQuizAttempt
from app.models.quiz import Question, Quiz
from app.schemas.quiz import QuestionCreate, QuizCreate


def create_quiz(db: Session, payload: QuizCreate) -> Quiz:
    quiz = Quiz(**payload.model_dump())
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return quiz


def create_question(db: Session, payload: QuestionCreate) -> Question:
    question = Question(**payload.model_dump())
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


def list_questions_by_lesson(db: Session, lesson_id: int) -> list[tuple[Question, int]]:
    rows = (
        db.query(Question, Quiz.lesson_id)
        .join(Quiz, Question.quiz_id == Quiz.id)
        .filter(Quiz.lesson_id == lesson_id)
        .order_by(Question.created_at.asc())
        .all()
    )
    return rows


def submit_quiz_answer(db: Session, user_id: int, question_id: int, answer: str) -> tuple[bool, str, str]:
    row = (
        db.query(Question, Quiz.lesson_id)
        .join(Quiz, Question.quiz_id == Quiz.id)
        .filter(Question.id == question_id)
        .first()
    )
    if row is None:
        raise ValueError('Question not found')

    question, lesson_id = row

    submitted_answer = answer.strip()
    is_correct = submitted_answer.lower() == question.correct_answer.strip().lower()

    attempt = UserQuizAttempt(
        user_id=user_id,
        lesson_id=lesson_id,
        question_id=question.id,
        answer=submitted_answer,
        is_correct=is_correct,
    )
    db.add(attempt)
    db.commit()

    feedback = 'Correct answer.' if is_correct else f'Incorrect. {question.explanation}'
    return is_correct, feedback, question.correct_answer

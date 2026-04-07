from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.progress import UserProgress
from app.schemas.progress import LessonProgressUpdate


def upsert_lesson_progress(db: Session, user_id: int, lesson_id: int, payload: LessonProgressUpdate) -> UserProgress:
    progress = (
        db.query(UserProgress)
        .filter(UserProgress.user_id == user_id, UserProgress.lesson_id == lesson_id)
        .first()
    )

    if progress is None:
        progress = UserProgress(
            user_id=user_id,
            lesson_id=lesson_id,
            completed=payload.completed,
            percentage=payload.percentage,
            last_position=payload.last_position,
        )
        db.add(progress)
    else:
        progress.completed = payload.completed
        progress.percentage = payload.percentage
        progress.last_position = payload.last_position

    db.commit()
    db.refresh(progress)
    return progress


def get_progress_summary(db: Session, user_id: int) -> tuple[int, int]:
    completed_count = (
        db.query(func.count(UserProgress.id))
        .filter(UserProgress.user_id == user_id, UserProgress.completed.is_(True))
        .scalar()
        or 0
    )
    average_percentage = (
        db.query(func.avg(UserProgress.percentage)).filter(UserProgress.user_id == user_id).scalar() or 0
    )
    return int(completed_count), int(average_percentage)

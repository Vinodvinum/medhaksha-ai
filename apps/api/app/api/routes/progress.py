from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.progress import LessonProgressResponse, LessonProgressUpdate, ProgressSummaryResponse
from app.services.progress_service import get_progress_summary, upsert_lesson_progress

router = APIRouter()


@router.post('/lessons/{lesson_id}', response_model=LessonProgressResponse)
def update_lesson_progress(
    lesson_id: int,
    payload: LessonProgressUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> LessonProgressResponse:
    progress = upsert_lesson_progress(db, current_user.id, lesson_id, payload)
    return LessonProgressResponse.model_validate(progress)


@router.get('/me', response_model=ProgressSummaryResponse)
def get_my_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProgressSummaryResponse:
    completed_count, average_percentage = get_progress_summary(db, current_user.id)
    return ProgressSummaryResponse(
        completed_lessons=completed_count,
        average_completion_percentage=average_percentage,
    )

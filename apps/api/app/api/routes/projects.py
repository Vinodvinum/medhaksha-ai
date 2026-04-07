from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.project import SubmissionCreate, SubmissionResponse
from app.services.submission_service import create_submission, list_submissions_by_user

router = APIRouter()


@router.post('/', response_model=SubmissionResponse)
def submit_project(
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubmissionResponse:
    submission = create_submission(db, current_user.id, payload)
    return SubmissionResponse.model_validate(submission)


@router.get('/me', response_model=list[SubmissionResponse])
def list_my_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SubmissionResponse]:
    return [SubmissionResponse.model_validate(item) for item in list_submissions_by_user(db, current_user.id)]

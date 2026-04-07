from sqlalchemy.orm import Session

from app.models.submission import Submission
from app.schemas.project import SubmissionCreate


def create_submission(db: Session, user_id: int, payload: SubmissionCreate) -> Submission:
    submission = Submission(user_id=user_id, **payload.model_dump())
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


def list_submissions_by_user(db: Session, user_id: int) -> list[Submission]:
    return db.query(Submission).filter(Submission.user_id == user_id).order_by(Submission.created_at.desc()).all()

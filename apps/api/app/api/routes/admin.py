from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.curriculum import (
    CurriculumImportLogResponse,
    CurriculumImportRequest,
    CurriculumImportResult,
    CurriculumRollbackRequest,
    CurriculumVersionResponse,
)
from app.services.curriculum_import_service import (
    import_curriculum,
    list_curriculum_logs,
    list_curriculum_versions,
    rollback_curriculum,
)

router = APIRouter()


def _resolve_curriculum_path(path_override: str | None) -> Path:
    default_path = Path(__file__).resolve().parents[3] / 'content' / 'curriculum.json'
    if path_override:
        path = Path(path_override).expanduser().resolve()
        return path
    return default_path


@router.post('/curriculum/import', response_model=CurriculumImportResult)
def import_curriculum_endpoint(
    payload: CurriculumImportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CurriculumImportResult:
    actor = payload.actor or str(getattr(current_user, 'email', 'system'))
    path = _resolve_curriculum_path(payload.path)
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'Curriculum file not found: {path}')

    try:
        result = import_curriculum(db, path, actor=actor)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    return CurriculumImportResult.model_validate(result)


@router.post('/curriculum/rollback', response_model=CurriculumImportResult)
def rollback_curriculum_endpoint(
    payload: CurriculumRollbackRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CurriculumImportResult:
    actor = payload.actor or str(getattr(current_user, 'email', 'system'))
    try:
        result = rollback_curriculum(db, payload.version, actor=actor)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error

    return CurriculumImportResult.model_validate(result)


@router.get('/curriculum/versions', response_model=list[CurriculumVersionResponse])
def list_curriculum_versions_endpoint(
    limit: int = Query(default=20, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[CurriculumVersionResponse]:
    _ = current_user
    return [CurriculumVersionResponse.model_validate(row) for row in list_curriculum_versions(db, limit=limit)]


@router.get('/curriculum/logs', response_model=list[CurriculumImportLogResponse])
def list_curriculum_logs_endpoint(
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[CurriculumImportLogResponse]:
    _ = current_user
    return [CurriculumImportLogResponse.model_validate(row) for row in list_curriculum_logs(db, limit=limit)]

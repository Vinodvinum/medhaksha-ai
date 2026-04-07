from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.core.rate_limit import api_rate_limiter
from app.db.session import get_db
from app.models.user import User
from app.schemas.code_execution import CodeExecutionRequest, CodeExecutionResponse
from app.services.code_execution_service import execute_code

router = APIRouter()


@router.post('/run', response_model=CodeExecutionResponse)
def run_code(
    payload: CodeExecutionRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CodeExecutionResponse:
    _ = db
    key = f'code-run:user:{current_user.id}'
    if not api_rate_limiter.allow(key, limit=40, period_seconds=60):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail='Rate limit exceeded for code execution.')
    return execute_code(payload)

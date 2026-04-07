import logging

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.dependencies import get_current_user
from app.core.rate_limit import api_rate_limiter
from app.db.session import get_db
from app.models.user import User
from app.schemas.assistant import AssistantRequest, AssistantResponse
from app.services.assistant_service import ask_llm, fallback_assistant_response, stream_llm_response

router = APIRouter()
logger = logging.getLogger(__name__)
settings = get_settings()


def _check_rate_limit(user: User, endpoint: str) -> None:
    allowed = api_rate_limiter.allow(
        key=f'assistant:{endpoint}:user:{user.id}',
        limit=max(settings.assistant_rate_limit_per_minute, 1),
        period_seconds=60,
    )
    # Add a broader API limiter for burst control.
    allowed = allowed and api_rate_limiter.allow(
        key=f'assistant-global:user:{user.id}',
        limit=max(settings.assistant_rate_limit_per_minute, 1),
        period_seconds=60,
    )
    if not allowed:
        logger.warning('Assistant rate limit exceeded: user_id=%s endpoint=%s', user.id, endpoint)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail='Rate limit exceeded. Please retry in a minute.',
        )


@router.post('/chat', response_model=AssistantResponse)
def assistant_chat(
    payload: AssistantRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AssistantResponse:
    _check_rate_limit(current_user, 'chat')
    try:
        return ask_llm(payload, db, current_user)
    except Exception as error:  # noqa: BLE001
        logger.exception('Assistant service failed: %s', error)
        return fallback_assistant_response(payload, db, current_user, reason='route_exception')


@router.post('/chat/stream')
def assistant_chat_stream(
    payload: AssistantRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StreamingResponse:
    _check_rate_limit(current_user, 'stream')
    generator = stream_llm_response(payload, db, current_user)
    return StreamingResponse(
        generator,
        media_type='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no',
        },
    )

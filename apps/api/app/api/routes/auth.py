from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.dependencies import get_current_user
from app.core.rate_limit import api_rate_limiter
from app.core.security import generate_csrf_token
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.auth import authenticate_user, create_user

router = APIRouter()
settings = get_settings()
SameSiteValue = Literal['lax', 'strict', 'none']


def _rate_limit_key(request: Request, scope: str) -> str:
    forwarded_for = request.headers.get('x-forwarded-for', '')
    client_ip = forwarded_for.split(',')[0].strip() if forwarded_for else (request.client.host if request.client else 'unknown')
    return f'{scope}:ip:{client_ip}'


def _normalize_samesite(value: str) -> SameSiteValue:
    normalized = value.lower().strip()
    if normalized in {'lax', 'strict', 'none'}:
        return normalized  # type: ignore[return-value]
    return 'lax'


def _auth_cookie_samesite() -> SameSiteValue:
    value = settings.auth_cookie_samesite
    if value in {'lax', 'strict', 'none'}:
        return value  # type: ignore[return-value]
    return _normalize_samesite(value)


def _csrf_cookie_samesite() -> SameSiteValue:
    return _normalize_samesite(settings.csrf_cookie_samesite)


@router.post('/register', response_model=UserResponse)
def register(user: UserCreate, request: Request, db: Session = Depends(get_db)) -> UserResponse:
    if not api_rate_limiter.allow(_rate_limit_key(request, 'auth-register'), limit=10, period_seconds=60):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail='Too many signup attempts.')

    try:
        created = create_user(db, user)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    return UserResponse.model_validate(created)


@router.post('/login', response_model=TokenResponse)
def login(
    credentials: UserLogin,
    response: Response,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    if not api_rate_limiter.allow(_rate_limit_key(request, 'auth-login'), limit=20, period_seconds=60):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail='Too many login attempts.')

    try:
        token = authenticate_user(db, credentials.email, credentials.password)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error)) from error

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    csrf_token = generate_csrf_token()
    response.set_cookie(
        key=settings.auth_cookie_name,
        value=token,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite=_auth_cookie_samesite(),
        domain=settings.auth_cookie_domain,
        path='/',
        expires=expires_at,
    )
    response.set_cookie(
        key=settings.csrf_cookie_name,
        value=csrf_token,
        httponly=False,
        secure=settings.csrf_cookie_secure,
        samesite=_csrf_cookie_samesite(),
        domain=settings.csrf_cookie_domain,
        path='/',
        expires=expires_at,
    )

    return TokenResponse(access_token=token, csrf_token=csrf_token)


@router.post('/logout')
def logout(response: Response) -> dict[str, str]:
    response.delete_cookie(
        key=settings.auth_cookie_name,
        domain=settings.auth_cookie_domain,
        path='/',
    )
    response.delete_cookie(
        key=settings.csrf_cookie_name,
        domain=settings.csrf_cookie_domain,
        path='/',
    )
    return {'status': 'ok'}


@router.get('/session', response_model=UserResponse)
def get_session(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import get_settings
from app.core.rate_limit import api_rate_limiter
from app.core.security import extract_subject


settings = get_settings()
UNSAFE_METHODS = {'POST', 'PUT', 'PATCH', 'DELETE'}
CSRF_EXEMPT_PATHS = {'/api/auth/login', '/api/auth/register'}


class AuthContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        request.state.token_subject = None
        request.state.auth_valid = False
        request.state.auth_via_cookie = False
        token: str | None = None

        auth_header = request.headers.get('Authorization', '')

        if auth_header.lower().startswith('bearer '):
            token = auth_header.split(' ', 1)[1].strip()
        else:
            token = request.cookies.get(settings.auth_cookie_name)
            if token:
                request.state.auth_via_cookie = True

        if token:
            subject = extract_subject(token)
            request.state.token_subject = subject
            request.state.auth_valid = subject is not None

        path = request.url.path
        method = request.method.upper()

        if path.startswith('/api/') and method in UNSAFE_METHODS:
            if path not in CSRF_EXEMPT_PATHS:
                cookie_token = request.cookies.get(settings.csrf_cookie_name)
                header_token = request.headers.get(settings.csrf_header_name)
                if not cookie_token or not header_token or cookie_token != header_token:
                    return JSONResponse({'detail': 'CSRF validation failed.'}, status_code=403)

            if getattr(request.state, 'auth_valid', False):
                subject = getattr(request.state, 'token_subject', None)
                if subject:
                    allowed = api_rate_limiter.allow(
                        key=f'protected:user:{subject}:path:{path}',
                        limit=max(settings.protected_rate_limit_per_minute, 1),
                        period_seconds=60,
                    )
                    if not allowed:
                        return JSONResponse({'detail': 'Rate limit exceeded.'}, status_code=429)

        response: Response = await call_next(request)
        return response

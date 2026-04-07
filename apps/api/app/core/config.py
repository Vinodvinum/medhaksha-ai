from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    database_url: str = 'postgresql+psycopg2://postgres:postgres@localhost:5432/career_tracks'
    jwt_secret_key: str = 'change-me'
    jwt_algorithm: str = 'HS256'
    access_token_expire_minutes: int = 60
    auth_cookie_name: str = 'ct_access_token'
    auth_cookie_secure: bool = False
    auth_cookie_samesite: str = 'lax'
    auth_cookie_domain: str | None = None
    csrf_cookie_name: str = 'ct_csrf_token'
    csrf_header_name: str = 'X-CSRF-Token'
    csrf_cookie_secure: bool = False
    csrf_cookie_samesite: str = 'lax'
    csrf_cookie_domain: str | None = None
    openai_api_key: str | None = None
    openai_model: str = 'gpt-4.1-mini'
    assistant_rate_limit_per_minute: int = 30
    code_execution_backend: str = 'auto'
    code_execution_timeout_seconds: int = 5
    code_execution_memory_mb: int = 128
    code_execution_max_output_chars: int = 20000
    code_execution_allow_subprocess_fallback: bool = False
    redis_url: str = 'redis://localhost:6379/0'
    redis_rate_limit_prefix: str = 'career_tracks_rl'
    redis_rate_limit_fail_open: bool = False
    protected_rate_limit_per_minute: int = 120
    cors_allow_origins: str = 'http://localhost:3000,http://localhost:3001,http://localhost:5173'

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_allow_origins.split(',') if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

from __future__ import annotations

from collections.abc import Generator
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user, get_db
from app.core.rate_limit import api_rate_limiter
from app.main import app


@pytest.fixture()
def mock_db() -> MagicMock:
    return MagicMock(name='mock_db_session')


@pytest.fixture()
def fake_user() -> SimpleNamespace:
    return SimpleNamespace(
        id=99,
        email='student@example.com',
        full_name='Test Student',
        role='learner',
        is_active=True,
        created_at=datetime.now(timezone.utc),
    )


@pytest.fixture()
def client(
    mock_db: MagicMock,
    fake_user: SimpleNamespace,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[TestClient, None, None]:
    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_current_user] = lambda: fake_user
    monkeypatch.setattr(api_rate_limiter, 'allow', lambda *args, **kwargs: True)

    with TestClient(app) as test_client:
        test_client.cookies.set('ct_csrf_token', 'test-csrf-token')
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture()
def csrf_headers() -> dict[str, str]:
    return {'X-CSRF-Token': 'test-csrf-token'}

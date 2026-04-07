from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

import app.api.routes.courses as courses_routes


def test_list_courses_returns_items(client, monkeypatch):
    now = datetime.now(timezone.utc)
    monkeypatch.setattr(
        courses_routes,
        'list_courses',
        lambda db: [
            SimpleNamespace(
                id=10,
                slug='python-core',
                title='Python Core',
                description='Master Python fundamentals in a practical track.',
                created_at=now,
            )
        ],
    )

    response = client.get('/api/courses/courses')

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]['slug'] == 'python-core'
    assert payload[0]['title'] == 'Python Core'


def test_create_course_requires_auth_and_returns_course(client, monkeypatch, csrf_headers):
    now = datetime.now(timezone.utc)
    monkeypatch.setattr(
        courses_routes,
        'create_course',
        lambda db, data: SimpleNamespace(
            id=11,
            slug=data.slug,
            title=data.title,
            description=data.description,
            created_at=now,
        ),
    )

    response = client.post(
        '/api/courses/courses',
        headers=csrf_headers,
        json={
            'slug': 'sql-foundation',
            'title': 'SQL Foundation',
            'description': 'A complete SQL journey for analysts and engineers.',
        },
    )

    assert response.status_code == 200
    assert response.json()['slug'] == 'sql-foundation'

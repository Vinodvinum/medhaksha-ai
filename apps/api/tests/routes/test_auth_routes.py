from __future__ import annotations

from types import SimpleNamespace

import app.api.routes.auth as auth_routes


def test_signup_success_returns_user(client, monkeypatch):
    created_user = SimpleNamespace(
        id=1,
        email='newuser@example.com',
        full_name='New User',
        role='learner',
    )

    monkeypatch.setattr(auth_routes, 'create_user', lambda db, payload: created_user)

    response = client.post(
        '/api/auth/register',
        json={
            'email': 'newuser@example.com',
            'password': 'StrongPass123!',
            'full_name': 'New User',
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload['email'] == 'newuser@example.com'
    assert payload['full_name'] == 'New User'
    assert payload['role'] == 'learner'


def test_login_sets_auth_and_csrf_cookie(client, monkeypatch):
    monkeypatch.setattr(auth_routes, 'authenticate_user', lambda db, email, password: 'jwt-test-token')
    monkeypatch.setattr(auth_routes, 'generate_csrf_token', lambda: 'csrf-value')

    response = client.post(
        '/api/auth/login',
        json={
            'email': 'newuser@example.com',
            'password': 'StrongPass123!',
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body['access_token'] == 'jwt-test-token'
    assert body['csrf_token'] == 'csrf-value'
    set_cookie_header = response.headers.get('set-cookie', '')
    assert 'ct_access_token=' in set_cookie_header
    assert 'ct_csrf_token=' in set_cookie_header

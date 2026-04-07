from __future__ import annotations

import app.api.routes.code_execution as code_routes
from app.schemas.code_execution import CodeExecutionResponse


def test_run_code_returns_execution_payload(client, monkeypatch, csrf_headers):
    monkeypatch.setattr(
        code_routes,
        'execute_code',
        lambda payload: CodeExecutionResponse(
            language='python',
            output='Hello, tests!',
            stdout='Hello, tests!',
            stderr='',
            success=True,
            passed=True,
            feedback='Execution completed.',
            execution_type='subprocess',
        ),
    )

    response = client.post(
        '/api/code/run',
        headers=csrf_headers,
        json={
            'language': 'python',
            'code': "print('Hello, tests!')",
            'exercise_id': 'py-1',
            'validate': True,
            'expected_keywords': ['print'],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload['success'] is True
    assert payload['passed'] is True
    assert payload['language'] == 'python'

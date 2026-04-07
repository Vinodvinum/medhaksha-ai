from __future__ import annotations

import app.api.routes.assistant as assistant_routes
from app.schemas.assistant import AssistantResponse


def test_assistant_chat_returns_mocked_response(client, monkeypatch, csrf_headers):
    monkeypatch.setattr(
        assistant_routes,
        'ask_llm',
        lambda payload, db, user: AssistantResponse(
            answer='Start with a simple loop and print each value.',
            source='mock-openai',
            session_id=7,
        ),
    )

    response = client.post(
        '/api/assistant/chat',
        headers=csrf_headers,
        json={
            'lesson_topic': 'Python loops',
            'question': 'How do for loops work?',
            'mode': 'explain',
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body['source'] == 'mock-openai'
    assert body['session_id'] == 7


def test_assistant_chat_handles_upstream_failure(client, monkeypatch, csrf_headers):
    def _raise_error(payload, db, user):
        raise RuntimeError('OpenAI timeout')

    monkeypatch.setattr(assistant_routes, 'ask_llm', _raise_error)

    response = client.post(
        '/api/assistant/chat',
        headers=csrf_headers,
        json={
            'lesson_topic': 'Python loops',
            'question': 'How do for loops work?',
            'mode': 'explain',
        },
    )

    assert response.status_code == 200
    assert response.json()['source'] == 'fallback'

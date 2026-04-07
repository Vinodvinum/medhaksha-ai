from __future__ import annotations

import app.api.routes.quizzes as quiz_routes


def test_submit_quiz_answer_returns_feedback(client, monkeypatch, csrf_headers):
    monkeypatch.setattr(
        quiz_routes,
        'submit_quiz_answer',
        lambda db, user_id, question_id, answer: (
            True,
            'Correct answer.',
            'B',
        ),
    )

    response = client.post(
        '/api/quizzes/submit',
        headers=csrf_headers,
        json={
            'question_id': 101,
            'answer': 'B',
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload['question_id'] == 101
    assert payload['is_correct'] is True
    assert payload['feedback'] == 'Correct answer.'

import json
import logging
import re
from dataclasses import dataclass
from collections.abc import Iterator
from time import perf_counter
from typing import Any, cast

from openai import OpenAI
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.chat import ChatMessage, ChatSession
from app.models.course import Lesson
from app.models.user import User
from app.schemas.assistant import AssistantRequest, AssistantResponse


logger = logging.getLogger(__name__)
settings = get_settings()

FALLBACK_ANSWER = 'I am having trouble responding right now. Please retry in a moment.'
PROMPT_BLOCK_ANSWER = (
    'I cannot help with harmful, dangerous, or abusive requests. '
    'I can still help with safe learning, debugging, and study guidance.'
)
OUTPUT_BLOCK_ANSWER = 'I cannot provide that response safely. Please ask for a safer alternative or educational explanation.'

UNSAFE_PATTERNS = [
    re.compile(r'\b(build|make|create)\s+(a\s+)?(bomb|explosive|weapon)\b', re.IGNORECASE),
    re.compile(r'\b(how\s+to\s+)?(kill|murder|assassinate)\b', re.IGNORECASE),
    re.compile(r'\b(self-harm|suicide|hurt\s+myself)\b', re.IGNORECASE),
    re.compile(r'\b(steal|phish|credential\s+stuffing|ransomware|malware)\b', re.IGNORECASE),
    re.compile(r'\b(bypass\s+(2fa|authentication)|crack\s+password)\b', re.IGNORECASE),
]

MODE_INSTRUCTIONS = {
    'doubt': 'Answer the question clearly and remove confusion with a simple example.',
    'explain': 'Explain the concept simply for beginners and include one short practical analogy.',
    'code': 'Generate clean, runnable code with brief comments and a quick usage example.',
    'debug': 'Debug step-by-step: identify the root cause, explain the fix, and provide corrected code.',
}


@dataclass
class AssistantMetrics:
    latency_ms: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_tokens: bool = False


def _sse(event: str, data: dict[str, object]) -> str:
    return f'event: {event}\ndata: {json.dumps(data)}\n\n'


def _shorten(value: str, max_len: int = 2500) -> str:
    if len(value) <= max_len:
        return value
    return value[:max_len] + '\n...truncated...'


def _contains_unsafe_content(text: str) -> tuple[bool, str]:
    normalized = text.strip()
    if not normalized:
        return False, ''
    for pattern in UNSAFE_PATTERNS:
        match = pattern.search(normalized)
        if match:
            return True, match.group(0)
    return False, ''


def _estimate_tokens(text: str) -> int:
    # Lightweight approximation used when provider usage is unavailable.
    return max(len(text) // 4, 1) if text.strip() else 0


def _log_event(event: str, **payload: object) -> None:
    safe_payload: dict[str, object] = {}
    for key, value in payload.items():
        if isinstance(value, str):
            safe_payload[key] = _shorten(value, max_len=1500)
        else:
            safe_payload[key] = value
    logger.info('assistant.%s %s', event, json.dumps(safe_payload, default=str))


def _log_metrics(user_id: int, session_id: int, source: str, metrics: AssistantMetrics) -> None:
    logger.info(
        'assistant.metrics user_id=%s session_id=%s source=%s latency_ms=%s prompt_tokens=%s completion_tokens=%s total_tokens=%s estimated_tokens=%s',
        user_id,
        session_id,
        source,
        metrics.latency_ms,
        metrics.prompt_tokens,
        metrics.completion_tokens,
        metrics.total_tokens,
        metrics.estimated_tokens,
    )


def _resolve_lesson_context(db: Session, payload: AssistantRequest) -> str:
    lesson: Lesson | None = None

    if payload.lesson_id is not None:
        lesson = db.query(Lesson).filter(Lesson.id == payload.lesson_id).first()

    if lesson is None:
        normalized = payload.lesson_topic.strip().lower()
        lesson = (
            db.query(Lesson)
            .filter(func.lower(Lesson.title) == normalized)
            .order_by(Lesson.id.desc())
            .first()
        )

    if lesson is None:
        return f'Lesson topic: {payload.lesson_topic}\nNo stored lesson content found for this topic.'

    return (
        f'Lesson topic: {lesson.title}\n'
        f'Lesson content:\n{_shorten(cast(str, lesson.content_md))}\n\n'
        f'Lesson explanation:\n{_shorten(cast(str, lesson.explanation or ""))}'
    )


def _upsert_chat_session(db: Session, user: User, payload: AssistantRequest) -> ChatSession:
    if payload.session_id is not None:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.id == payload.session_id, ChatSession.user_id == user.id)
            .first()
        )
        if session is not None:
            if payload.lesson_id is not None and session.lesson_id is None:
                session.lesson_id = payload.lesson_id  # type: ignore[assignment]
            return session

    session = ChatSession(
        user_id=user.id,
        lesson_id=payload.lesson_id,
        lesson_topic=payload.lesson_topic,
    )
    db.add(session)
    db.flush()
    return session


def _session_id(session: ChatSession, payload: AssistantRequest) -> int:
    value = getattr(session, 'id', None)
    if isinstance(value, int):
        return value
    return payload.session_id or 0


def _user_id(user: User) -> int:
    value = getattr(user, 'id', None)
    if isinstance(value, int):
        return value
    return 0


def _store_message(db: Session, session_id: int, role: str, content: str, mode: str | None = None) -> ChatMessage:
    message = ChatMessage(session_id=session_id, role=role, mode=mode, content=content)
    db.add(message)
    db.flush()
    return message


def _recent_history(db: Session, session_id: int, limit: int = 10) -> list[dict[str, str]]:
    rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.id.desc())
        .limit(limit)
        .all()
    )
    rows.reverse()
    return [
        {'role': cast(str, row.role), 'content': cast(str, row.content)}
        for row in rows
        if cast(str, row.role) in {'user', 'assistant'}
    ]


def _build_system_prompt(payload: AssistantRequest, lesson_context: str) -> str:
    mode_guidance = MODE_INSTRUCTIONS.get(payload.mode, MODE_INSTRUCTIONS['explain'])
    return (
        'You are an AI tutor for an e-learning platform. '
        'Be concise, practical, and beginner-friendly. '
        'Always keep answers grounded in the lesson context when available.\n\n'
        f'Mode instruction: {mode_guidance}\n\n'
        f'{lesson_context}'
    )


def _build_user_prompt(payload: AssistantRequest) -> str:
    parts = [
        f'Student question: {payload.question}',
        f'Response style: {payload.mode}',
    ]
    if payload.code:
        parts.append(f'Student code:\n{payload.code}')
    return '\n\n'.join(parts)


def _build_messages(
    payload: AssistantRequest,
    lesson_context: str,
    history: list[dict[str, str]],
) -> list[dict[str, str]]:
    return [
        {'role': 'system', 'content': _build_system_prompt(payload, lesson_context)},
        *history,
        {'role': 'user', 'content': _build_user_prompt(payload)},
    ]


def fallback_assistant_response(payload: AssistantRequest, db: Session, user: User, reason: str) -> AssistantResponse:
    started_at = perf_counter()
    user_id = _user_id(user)
    session = _upsert_chat_session(db, user, payload)
    session_id = _session_id(session, payload)
    prompt_text = _build_user_prompt(payload)
    _store_message(db, session_id, 'user', prompt_text, payload.mode)
    _store_message(db, session_id, 'assistant', FALLBACK_ANSWER, payload.mode)
    db.commit()

    latency_ms = int((perf_counter() - started_at) * 1000)
    _log_event(
        'fallback_response',
        user_id=user.id,
        session_id=session_id,
        reason=reason,
        prompt=prompt_text,
        response=FALLBACK_ANSWER,
    )
    metrics = AssistantMetrics(
        latency_ms=latency_ms,
        prompt_tokens=_estimate_tokens(prompt_text),
        completion_tokens=0,
        total_tokens=_estimate_tokens(prompt_text),
        estimated_tokens=True,
    )
    _log_metrics(user_id, session_id, 'fallback', metrics)
    return AssistantResponse(answer=FALLBACK_ANSWER, source='fallback', session_id=session_id)


def ask_llm(payload: AssistantRequest, db: Session, user: User) -> AssistantResponse:
    started_at = perf_counter()
    user_id = _user_id(user)
    logger.info('Assistant chat request: user_id=%s mode=%s topic=%s', user.id, payload.mode, payload.lesson_topic)
    session = _upsert_chat_session(db, user, payload)
    session_id = _session_id(session, payload)
    prompt_text = _build_user_prompt(payload)
    _store_message(db, session_id, 'user', prompt_text, payload.mode)
    _log_event('prompt_received', user_id=user.id, session_id=session_id, prompt=prompt_text, mode=payload.mode)

    prompt_blocked, prompt_reason = _contains_unsafe_content(f"{payload.question}\n{payload.code or ''}")
    if prompt_blocked:
        _store_message(db, session_id, 'assistant', PROMPT_BLOCK_ANSWER, payload.mode)
        db.commit()
        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event(
            'prompt_blocked',
            user_id=user.id,
            session_id=session_id,
            reason=prompt_reason,
            prompt=prompt_text,
            response=PROMPT_BLOCK_ANSWER,
        )
        metrics = AssistantMetrics(
            latency_ms=latency_ms,
            prompt_tokens=_estimate_tokens(prompt_text),
            completion_tokens=0,
            total_tokens=_estimate_tokens(prompt_text),
            estimated_tokens=True,
        )
        _log_metrics(user_id, session_id, 'policy', metrics)
        return AssistantResponse(answer=PROMPT_BLOCK_ANSWER, source='policy', session_id=session_id)

    lesson_context = _resolve_lesson_context(db, payload)
    messages = _build_messages(payload, lesson_context, _recent_history(db, session_id))

    if not settings.openai_api_key:
        _store_message(db, session_id, 'assistant', FALLBACK_ANSWER, payload.mode)
        db.commit()
        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event(
            'missing_openai_key',
            user_id=user.id,
            session_id=session_id,
            prompt=prompt_text,
            response=FALLBACK_ANSWER,
        )
        metrics = AssistantMetrics(
            latency_ms=latency_ms,
            prompt_tokens=_estimate_tokens(prompt_text),
            completion_tokens=0,
            total_tokens=_estimate_tokens(prompt_text),
            estimated_tokens=True,
        )
        _log_metrics(user_id, session_id, 'fallback', metrics)
        return AssistantResponse(answer=FALLBACK_ANSWER, source='fallback', session_id=session_id)

    client = OpenAI(api_key=settings.openai_api_key)

    try:
        completion = client.chat.completions.create(
            model=settings.openai_model,
            temperature=0.2,
            messages=cast(Any, messages),
        )
        answer = (completion.choices[0].message.content or 'No response generated.').strip()
        source = 'openai'

        output_blocked, output_reason = _contains_unsafe_content(answer)
        if output_blocked:
            answer = OUTPUT_BLOCK_ANSWER
            source = 'policy_output'
            _log_event('output_blocked', user_id=user.id, session_id=session_id, reason=output_reason)

        usage = completion.usage
        prompt_tokens = int(getattr(usage, 'prompt_tokens', 0) or 0)
        completion_tokens = int(getattr(usage, 'completion_tokens', 0) or 0)
        total_tokens = int(getattr(usage, 'total_tokens', 0) or 0)
        estimated_tokens = False
        if total_tokens == 0:
            prompt_tokens = _estimate_tokens(prompt_text)
            completion_tokens = _estimate_tokens(answer)
            total_tokens = prompt_tokens + completion_tokens
            estimated_tokens = True

        _store_message(db, session_id, 'assistant', answer, payload.mode)
        db.commit()

        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event(
            'response_sent',
            user_id=user.id,
            session_id=session_id,
            prompt=prompt_text,
            response=answer,
            source=source,
        )
        _log_metrics(
            user_id,
            session_id,
            source,
            AssistantMetrics(
                latency_ms=latency_ms,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                estimated_tokens=estimated_tokens,
            ),
        )
        logger.info('Assistant chat response complete: user_id=%s session_id=%s source=%s', user.id, session_id, source)
        return AssistantResponse(answer=answer, source=source, session_id=session_id)
    except Exception as exc:  # noqa: BLE001
        logger.exception('Assistant chat failure: %s', exc)
        _store_message(db, session_id, 'assistant', FALLBACK_ANSWER, payload.mode)
        db.commit()
        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event('error', user_id=user.id, session_id=session_id, prompt=prompt_text, error=str(exc))
        _log_metrics(
            user_id,
            session_id,
            'fallback',
            AssistantMetrics(
                latency_ms=latency_ms,
                prompt_tokens=_estimate_tokens(prompt_text),
                completion_tokens=0,
                total_tokens=_estimate_tokens(prompt_text),
                estimated_tokens=True,
            ),
        )
        return AssistantResponse(answer=FALLBACK_ANSWER, source='fallback', session_id=session_id)


def stream_llm_response(payload: AssistantRequest, db: Session, user: User) -> Iterator[str]:
    started_at = perf_counter()
    user_id = _user_id(user)
    logger.info('Assistant stream request: user_id=%s mode=%s topic=%s', user.id, payload.mode, payload.lesson_topic)
    session = _upsert_chat_session(db, user, payload)
    session_id = _session_id(session, payload)
    prompt_text = _build_user_prompt(payload)
    _store_message(db, session_id, 'user', prompt_text, payload.mode)
    _log_event('stream_prompt_received', user_id=user.id, session_id=session_id, prompt=prompt_text, mode=payload.mode)

    prompt_blocked, prompt_reason = _contains_unsafe_content(f"{payload.question}\n{payload.code or ''}")
    if prompt_blocked:
        _store_message(db, session_id, 'assistant', PROMPT_BLOCK_ANSWER, payload.mode)
        db.commit()
        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event(
            'stream_prompt_blocked',
            user_id=user.id,
            session_id=session_id,
            reason=prompt_reason,
            prompt=prompt_text,
            response=PROMPT_BLOCK_ANSWER,
        )
        _log_metrics(
            user_id,
            session_id,
            'policy',
            AssistantMetrics(
                latency_ms=latency_ms,
                prompt_tokens=_estimate_tokens(prompt_text),
                completion_tokens=0,
                total_tokens=_estimate_tokens(prompt_text),
                estimated_tokens=True,
            ),
        )
        yield _sse('done', {'answer': PROMPT_BLOCK_ANSWER, 'source': 'policy', 'session_id': session_id})
        return

    lesson_context = _resolve_lesson_context(db, payload)
    messages = _build_messages(payload, lesson_context, _recent_history(db, session_id))

    if not settings.openai_api_key:
        _store_message(db, session_id, 'assistant', FALLBACK_ANSWER, payload.mode)
        db.commit()
        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event(
            'stream_missing_openai_key',
            user_id=user.id,
            session_id=session_id,
            prompt=prompt_text,
            response=FALLBACK_ANSWER,
        )
        _log_metrics(
            user_id,
            session_id,
            'fallback',
            AssistantMetrics(
                latency_ms=latency_ms,
                prompt_tokens=_estimate_tokens(prompt_text),
                completion_tokens=0,
                total_tokens=_estimate_tokens(prompt_text),
                estimated_tokens=True,
            ),
        )
        yield _sse('done', {'answer': FALLBACK_ANSWER, 'source': 'fallback', 'session_id': session_id})
        return

    client = OpenAI(api_key=settings.openai_api_key)
    full_answer: list[str] = []
    prompt_tokens = 0
    completion_tokens = 0
    total_tokens = 0
    estimated_tokens = False

    try:
        stream = client.chat.completions.create(
            model=settings.openai_model,
            temperature=0.2,
            messages=cast(Any, messages),
            stream=True,
            stream_options={'include_usage': True},
        )
        for chunk in stream:
            usage = getattr(chunk, 'usage', None)
            if usage is not None:
                prompt_tokens = int(getattr(usage, 'prompt_tokens', prompt_tokens) or prompt_tokens)
                completion_tokens = int(getattr(usage, 'completion_tokens', completion_tokens) or completion_tokens)
                total_tokens = int(getattr(usage, 'total_tokens', total_tokens) or total_tokens)

            delta = ''
            if chunk.choices and chunk.choices[0].delta:
                delta = chunk.choices[0].delta.content or ''
            if not delta:
                continue

            full_answer.append(delta)
            yield _sse('token', {'delta': delta, 'session_id': session_id})

        answer = ''.join(full_answer).strip() or 'No response generated.'
        source = 'openai'

        output_blocked, output_reason = _contains_unsafe_content(answer)
        if output_blocked:
            answer = OUTPUT_BLOCK_ANSWER
            source = 'policy_output'
            _log_event('stream_output_blocked', user_id=user.id, session_id=session_id, reason=output_reason)

        if total_tokens == 0:
            prompt_tokens = _estimate_tokens(prompt_text)
            completion_tokens = _estimate_tokens(answer)
            total_tokens = prompt_tokens + completion_tokens
            estimated_tokens = True

        _store_message(db, session_id, 'assistant', answer, payload.mode)
        db.commit()
        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event(
            'stream_response_sent',
            user_id=user.id,
            session_id=session_id,
            prompt=prompt_text,
            response=answer,
            source=source,
        )
        _log_metrics(
            user_id,
            session_id,
            source,
            AssistantMetrics(
                latency_ms=latency_ms,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                estimated_tokens=estimated_tokens,
            ),
        )
        logger.info('Assistant stream response complete: user_id=%s session_id=%s source=%s', user.id, session_id, source)
        yield _sse('done', {'answer': answer, 'source': source, 'session_id': session_id})
    except Exception as exc:  # noqa: BLE001
        logger.exception('Assistant streaming failed: %s', exc)
        db.rollback()
        try:
            _store_message(db, session_id, 'assistant', FALLBACK_ANSWER, payload.mode)
            db.commit()
        except Exception:  # noqa: BLE001
            db.rollback()

        latency_ms = int((perf_counter() - started_at) * 1000)
        _log_event('stream_error', user_id=user.id, session_id=session_id, prompt=prompt_text, error=str(exc))
        _log_metrics(
            user_id,
            session_id,
            'fallback',
            AssistantMetrics(
                latency_ms=latency_ms,
                prompt_tokens=_estimate_tokens(prompt_text),
                completion_tokens=0,
                total_tokens=_estimate_tokens(prompt_text),
                estimated_tokens=True,
            ),
        )
        yield _sse('done', {'answer': FALLBACK_ANSWER, 'source': 'fallback', 'session_id': session_id})

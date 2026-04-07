from fastapi import APIRouter

router = APIRouter()


@router.get('/endpoints')
def example_endpoints() -> dict[str, list[str]]:
    return {
        'auth': [
            'POST /api/auth/register',
            'POST /api/auth/login',
            'POST /api/auth/logout',
            'GET /api/auth/session',
        ],
        'courses': [
            'POST /api/courses/courses',
            'GET /api/courses/courses',
            'POST /api/courses/modules',
            'GET /api/courses/courses/{course_id}/modules',
            'POST /api/courses/lessons',
            'GET /api/courses/modules/{module_id}/lessons',
        ],
        'progress': [
            'POST /api/progress/lessons/{lesson_id}',
            'GET /api/progress/me',
        ],
        'quizzes': [
            'POST /api/quizzes/',
            'POST /api/quizzes/questions',
            'GET /api/quizzes/lessons/{lesson_id}',
            'POST /api/quizzes/submit',
        ],
        'code': [
            'POST /api/code/run',
        ],
        'assistant': [
            'POST /api/assistant/chat (auth required)',
            'POST /api/assistant/chat/stream (auth required, SSE)',
        ],
        'submissions': [
            'POST /api/submissions/',
            'GET /api/submissions/me',
        ],
    }

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, assistant, auth, code_execution, courses, examples, progress, projects, quizzes
from app.core.auth_middleware import AuthContextMiddleware
from app.core.config import get_settings

app = FastAPI(title='Career Tracks API', version='0.1.0')
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
app.add_middleware(AuthContextMiddleware)

app.include_router(auth.router, prefix='/api/auth', tags=['auth'])
app.include_router(courses.router, prefix='/api/courses', tags=['courses'])
app.include_router(progress.router, prefix='/api/progress', tags=['progress'])
app.include_router(quizzes.router, prefix='/api/quizzes', tags=['quizzes'])
app.include_router(projects.router, prefix='/api/submissions', tags=['submissions'])
app.include_router(code_execution.router, prefix='/api/code', tags=['code'])
app.include_router(assistant.router, prefix='/api/assistant', tags=['assistant'])
app.include_router(examples.router, prefix='/api/examples', tags=['examples'])
app.include_router(admin.router, prefix='/api/admin', tags=['admin'])


@app.get('/health')
def health_check() -> dict[str, str]:
    return {'status': 'ok'}

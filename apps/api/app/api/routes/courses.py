from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.course import (
    CourseCreate,
    CourseResponse,
    LessonCreate,
    LessonResponse,
    ModuleCreate,
    ModuleResponse,
)
from app.services.course_service import (
    create_course,
    create_lesson,
    create_module,
    list_courses,
    list_lessons_by_module,
    list_modules_by_course,
)

router = APIRouter()


@router.post('/courses', response_model=CourseResponse)
def create_course_endpoint(
    payload: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CourseResponse:
    _ = current_user
    return CourseResponse.model_validate(create_course(db, payload))


@router.get('/courses', response_model=list[CourseResponse])
def list_courses_endpoint(db: Session = Depends(get_db)) -> list[CourseResponse]:
    return [CourseResponse.model_validate(item) for item in list_courses(db)]


@router.post('/modules', response_model=ModuleResponse)
def create_module_endpoint(
    payload: ModuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ModuleResponse:
    _ = current_user
    return ModuleResponse.model_validate(create_module(db, payload))


@router.get('/courses/{course_id}/modules', response_model=list[ModuleResponse])
def list_modules_endpoint(course_id: int, db: Session = Depends(get_db)) -> list[ModuleResponse]:
    return [ModuleResponse.model_validate(item) for item in list_modules_by_course(db, course_id)]


@router.post('/lessons', response_model=LessonResponse)
def create_lesson_endpoint(
    payload: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> LessonResponse:
    _ = current_user
    return LessonResponse.model_validate(create_lesson(db, payload))


@router.get('/modules/{module_id}/lessons', response_model=list[LessonResponse])
def list_lessons_endpoint(module_id: int, db: Session = Depends(get_db)) -> list[LessonResponse]:
    return [LessonResponse.model_validate(item) for item in list_lessons_by_module(db, module_id)]

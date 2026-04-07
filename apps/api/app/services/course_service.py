from sqlalchemy.orm import Session

from app.models.course import Course, Lesson, Module
from app.schemas.course import CourseCreate, LessonCreate, ModuleCreate


def create_course(db: Session, payload: CourseCreate) -> Course:
    course = Course(**payload.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


def list_courses(db: Session) -> list[Course]:
    return db.query(Course).order_by(Course.created_at.desc()).all()


def create_module(db: Session, payload: ModuleCreate) -> Module:
    module = Module(**payload.model_dump())
    db.add(module)
    db.commit()
    db.refresh(module)
    return module


def list_modules_by_course(db: Session, course_id: int) -> list[Module]:
    return db.query(Module).filter(Module.course_id == course_id).order_by(Module.order_index.asc()).all()


def create_lesson(db: Session, payload: LessonCreate) -> Lesson:
    lesson = Lesson(**payload.model_dump())
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


def list_lessons_by_module(db: Session, module_id: int) -> list[Lesson]:
    return db.query(Lesson).filter(Lesson.module_id == module_id).order_by(Lesson.order_index.asc()).all()

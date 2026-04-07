import json
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, cast

from sqlalchemy.orm import Session

from app.models.course import Course, Lesson, Module
from app.models.curriculum import CurriculumImportLog, CurriculumVersion
from app.schemas.curriculum import (
    CurriculumDocument,
    ExerciseItem,
    LessonContent,
    ModuleContent,
    ProjectContent,
    TrackContent,
)


def _slugify(value: str) -> str:
    slug = re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')
    return slug or 'item'


def _lesson_content_md(lesson: LessonContent) -> str:
    return (
        f"# {lesson.title}\n\n"
        f"{lesson.explanation}\n\n"
        f"## Expected Output\n{lesson.expected_output}"
    )


def _project_to_lesson(project: ProjectContent) -> LessonContent:
    exercise_items = [ExerciseItem(question=f'Deliverable: {item}') for item in project.deliverables]
    return LessonContent(
        title=project.title,
        explanation=project.description,
        code_examples=[],
        exercises=exercise_items,
        expected_output='Project submission with required deliverables completed.',
    )


def _upsert_course(db: Session, track: TrackContent) -> Course:
    course_slug = _slugify(track.name)
    course: Any = db.query(Course).filter(Course.slug == course_slug).first()

    if course is None:
        course = Course(slug=course_slug, title=track.name, description=track.description)
        db.add(course)
        db.flush()
    else:
        course.title = track.name
        course.description = track.description

    return cast(Course, course)


def _upsert_module(db: Session, course_id: int, module: ModuleContent, order_index: int) -> Module:
    module_slug = _slugify(module.name)
    row: Any = db.query(Module).filter(Module.course_id == course_id, Module.slug == module_slug).first()

    description = f'{module.level} module. Mini project: {module.mini_project}'
    if row is None:
        row = Module(
            course_id=course_id,
            slug=module_slug,
            title=module.name,
            description=description,
            order_index=order_index,
        )
        db.add(row)
        db.flush()
    else:
        row.title = module.name
        row.description = description
        row.order_index = order_index

    return cast(Module, row)


def _upsert_lesson(
    db: Session,
    module_id: int,
    lesson: LessonContent,
    order_index: int,
    lesson_type: str = 'tutorial',
) -> Lesson:
    lesson_slug = _slugify(lesson.title)
    row: Any = db.query(Lesson).filter(Lesson.module_id == module_id, Lesson.slug == lesson_slug).first()

    payload = {
        'title': lesson.title,
        'content_md': _lesson_content_md(lesson),
        'explanation': lesson.explanation,
        'code_examples': [example.model_dump() for example in lesson.code_examples],
        'exercises': [exercise.model_dump() for exercise in lesson.exercises],
        'expected_output': lesson.expected_output,
        'lesson_type': lesson_type,
        'order_index': order_index,
    }

    if row is None:
        row = Lesson(module_id=module_id, slug=lesson_slug, **payload)
        db.add(row)
        db.flush()
    else:
        for key, value in payload.items():
            setattr(row, key, value)

    return cast(Lesson, row)


def _upsert_capstone_module(db: Session, course_id: int) -> Module:
    module_slug = 'capstone-projects'
    row: Any = db.query(Module).filter(Module.course_id == course_id, Module.slug == module_slug).first()

    if row is None:
        row = Module(
            course_id=course_id,
            slug=module_slug,
            title='Capstone Projects',
            description='Final portfolio-grade projects for this career track.',
            order_index=10_000,
        )
        db.add(row)
        db.flush()
    else:
        row.title = 'Capstone Projects'
        row.description = 'Final portfolio-grade projects for this career track.'
        row.order_index = 10_000

    return cast(Module, row)


def _payload_checksum(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()


def _log_curriculum_event(
    db: Session,
    *,
    version_id: int | None,
    action: str,
    status: str,
    actor: str | None,
    message: str,
) -> None:
    db.add(
        CurriculumImportLog(
            version_id=version_id,
            action=action,
            status=status,
            actor=actor,
            message=message,
        )
    )


def _apply_document(db: Session, document: CurriculumDocument) -> dict[str, int]:

    imported_courses = 0
    imported_modules = 0
    imported_lessons = 0

    for track in document.tracks:
        course = _upsert_course(db, track)
        course_id = cast(int, course.id)
        imported_courses += 1

        for module_index, module in enumerate(track.modules, start=1):
            module_row = _upsert_module(db, course_id, module, module_index)
            module_id = cast(int, module_row.id)
            imported_modules += 1

            lesson_order = 1
            for lesson in module.lessons:
                _upsert_lesson(db, module_id, lesson, lesson_order, lesson_type='tutorial')
                imported_lessons += 1
                lesson_order += 1

            for project in module.projects:
                project_lesson = _project_to_lesson(project)
                _upsert_lesson(db, module_id, project_lesson, lesson_order, lesson_type='project')
                imported_lessons += 1
                lesson_order += 1

        capstone_module = _upsert_capstone_module(db, course_id)
        capstone_module_id = cast(int, capstone_module.id)
        imported_modules += 1

        for capstone_index, capstone in enumerate(track.capstone_projects, start=1):
            capstone_lesson = LessonContent(
                title=capstone,
                explanation='Complete this capstone to demonstrate end-to-end practical mastery.',
                code_examples=[],
                exercises=[ExerciseItem(question='Submit architecture/design + implementation + results summary.')],
                expected_output='A complete capstone project submission with documentation and demo.',
            )
            _upsert_lesson(db, capstone_module_id, capstone_lesson, capstone_index, lesson_type='capstone')
            imported_lessons += 1

    return {
        'courses': imported_courses,
        'modules': imported_modules,
        'lessons': imported_lessons,
    }


def import_curriculum(db: Session, curriculum_path: Path, actor: str | None = None) -> dict[str, int | str]:
    payload = json.loads(curriculum_path.read_text(encoding='utf-8'))
    document = CurriculumDocument.model_validate(payload)
    checksum = _payload_checksum(payload)

    existing_version = db.query(CurriculumVersion).filter(CurriculumVersion.version == document.version).first()
    action = 'import' if existing_version is None else 'update'
    version_id: int | None = cast(int | None, existing_version.id if existing_version is not None else None)

    try:
        if existing_version is None:
            version_row = CurriculumVersion(
                version=document.version,
                checksum=checksum,
                payload_json=payload,
                is_active=False,
            )
            db.add(version_row)
            db.flush()
        else:
            version_row = existing_version
            version_row_any = cast(Any, version_row)
            version_row_any.checksum = checksum
            version_row_any.payload_json = payload

        version_id = cast(int, version_row.id)
        counts = _apply_document(db, document)

        db.query(CurriculumVersion).update({CurriculumVersion.is_active: False})
        version_row_any = cast(Any, version_row)
        version_row_any.is_active = True
        version_row_any.activated_at = datetime.now(timezone.utc)
        db.flush()

        _log_curriculum_event(
            db,
            version_id=version_id,
            action=action,
            status='success',
            actor=actor,
            message=f'Curriculum {action} completed from {curriculum_path.name}',
        )

        db.commit()
        return {
            **counts,
            'action': action,
            'version': document.version,
            'checksum': checksum,
        }
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        _log_curriculum_event(
            db,
            version_id=version_id,
            action=action,
            status='failed',
            actor=actor,
            message=str(exc),
        )
        db.commit()
        raise


def rollback_curriculum(db: Session, version: str, actor: str | None = None) -> dict[str, int | str]:
    version_row = db.query(CurriculumVersion).filter(CurriculumVersion.version == version).first()
    if version_row is None:
        raise ValueError(f'Curriculum version not found: {version}')

    try:
        version_row_any = cast(Any, version_row)
        payload = cast(dict[str, Any], version_row_any.payload_json)
        document = CurriculumDocument.model_validate(payload)
        counts = _apply_document(db, document)

        db.query(CurriculumVersion).update({CurriculumVersion.is_active: False})
        version_row_any.is_active = True
        version_row_any.activated_at = datetime.now(timezone.utc)
        db.flush()

        _log_curriculum_event(
            db,
            version_id=cast(int, version_row.id),
            action='rollback',
            status='success',
            actor=actor,
            message=f'Curriculum rollback completed to version {version}',
        )
        db.commit()

        return {
            **counts,
            'action': 'rollback',
            'version': document.version,
            'checksum': cast(str, version_row_any.checksum),
        }
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        _log_curriculum_event(
            db,
            version_id=cast(int, version_row.id),
            action='rollback',
            status='failed',
            actor=actor,
            message=str(exc),
        )
        db.commit()
        raise


def list_curriculum_versions(db: Session, limit: int = 20) -> list[CurriculumVersion]:
    return (
        db.query(CurriculumVersion)
        .order_by(CurriculumVersion.created_at.desc())
        .limit(max(limit, 1))
        .all()
    )


def list_curriculum_logs(db: Session, limit: int = 50) -> list[CurriculumImportLog]:
    return (
        db.query(CurriculumImportLog)
        .order_by(CurriculumImportLog.created_at.desc())
        .limit(max(limit, 1))
        .all()
    )

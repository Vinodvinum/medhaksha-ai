from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError

from app.db.session import Base, SessionLocal, engine
from app.services.curriculum_import_service import import_curriculum


def main() -> None:
    curriculum_path = Path(__file__).resolve().parent / 'content' / 'curriculum.json'
    if not curriculum_path.exists():
        raise FileNotFoundError(f'Curriculum file not found: {curriculum_path}')

    # Ensure required tables exist for first-time imports.
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        result = import_curriculum(db, curriculum_path)
    except SQLAlchemyError:
        db.rollback()
        raise
    finally:
        db.close()

    print(
        'Curriculum import completed successfully. '
        f"Action: {result['action']}, Version: {result['version']}, "
        f"Courses: {result['courses']}, Modules: {result['modules']}, Lessons: {result['lessons']}"
    )


if __name__ == '__main__':
    main()

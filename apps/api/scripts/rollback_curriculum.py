from __future__ import annotations

import argparse

from app.db.session import SessionLocal
from app.services.curriculum_import_service import rollback_curriculum


def main() -> None:
    parser = argparse.ArgumentParser(description='Rollback curriculum content to a recorded version.')
    parser.add_argument('version', help='Target curriculum version, e.g. 1.0.0')
    parser.add_argument('--actor', default='script', help='Actor label to record in audit logs')
    args = parser.parse_args()

    db = SessionLocal()
    try:
        result = rollback_curriculum(db, args.version, actor=args.actor)
    finally:
        db.close()

    print(
        'Curriculum rollback completed. '
        f"Version: {result['version']}, Courses: {result['courses']}, Modules: {result['modules']}, Lessons: {result['lessons']}"
    )


if __name__ == '__main__':
    main()

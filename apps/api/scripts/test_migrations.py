from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from sqlalchemy import create_engine, inspect, text


REQUIRED_TABLES = {
    'users',
    'courses',
    'modules',
    'lessons',
    'quizzes',
    'questions',
    'user_progress',
    'user_quiz_attempts',
    'submissions',
    'chat_sessions',
    'chat_messages',
    'curriculum_versions',
    'curriculum_import_logs',
    'alembic_version',
}


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    api_dir = repo_root / 'apps' / 'api'

    with tempfile.TemporaryDirectory(prefix='alembic_migration_test_') as temp_dir:
        db_path = Path(temp_dir) / 'migration_test.db'
        db_url = f'sqlite:///{db_path.as_posix()}'
        env = os.environ.copy()
        env['DATABASE_URL'] = db_url

        subprocess.run(
            ['python', '-m', 'alembic', 'upgrade', 'head'],
            cwd=api_dir,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )

        engine = create_engine(db_url)
        try:
            inspector = inspect(engine)
            tables = set(inspector.get_table_names())
            missing = sorted(REQUIRED_TABLES - tables)
            if missing:
                raise SystemExit(f'Missing expected tables after migration: {missing}')

            with engine.connect() as connection:
                current = connection.execute(text('SELECT version_num FROM alembic_version')).scalar_one()
            print(f'Migration test passed. Current revision: {current}')
        finally:
            engine.dispose()


if __name__ == '__main__':
    main()

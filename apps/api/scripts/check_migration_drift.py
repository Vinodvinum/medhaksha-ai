from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    api_dir = repo_root / 'apps' / 'api'

    with tempfile.TemporaryDirectory(prefix='alembic_drift_') as temp_dir:
        db_path = Path(temp_dir) / 'drift_check.db'
        env = os.environ.copy()
        env['DATABASE_URL'] = f'sqlite:///{db_path.as_posix()}'

        # Build DB to migration head first.
        subprocess.run(
            ['python', '-m', 'alembic', 'upgrade', 'head'],
            cwd=api_dir,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )

        # Fail if model metadata differs from migration head.
        check = subprocess.run(
            ['python', '-m', 'alembic', 'check'],
            cwd=api_dir,
            env=env,
            capture_output=True,
            text=True,
        )

        if check.returncode != 0:
            print(check.stdout)
            print(check.stderr)
            raise SystemExit(1)

        print('Alembic drift check passed: models match migration head.')


if __name__ == '__main__':
    main()

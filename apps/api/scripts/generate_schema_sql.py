from __future__ import annotations

import os
import subprocess
from pathlib import Path


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    api_dir = repo_root / 'apps' / 'api'
    output_file = repo_root / 'infra' / 'database-schema.sql'

    env = os.environ.copy()
    env.setdefault('DATABASE_URL', 'postgresql+psycopg2://postgres:postgres@localhost:5432/career_tracks')

    command = ['python', '-m', 'alembic', 'upgrade', 'head', '--sql']
    result = subprocess.run(
        command,
        cwd=api_dir,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )

    header = (
        '-- AUTO-GENERATED FROM ALEMBIC MIGRATIONS\n'
        '-- Source of truth: apps/api/alembic/versions\n'
        '-- Regenerate with: python apps/api/scripts/generate_schema_sql.py\n\n'
    )
    output_file.write_text(header + result.stdout, encoding='utf-8')
    print(f'Wrote schema SQL to {output_file}')


if __name__ == '__main__':
    main()

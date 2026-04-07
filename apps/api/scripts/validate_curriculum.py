from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator


api_dir = Path(__file__).resolve().parents[1]
if str(api_dir) not in sys.path:
    sys.path.insert(0, str(api_dir))

from app.schemas.curriculum import CurriculumDocument


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    api_dir = repo_root / 'apps' / 'api'
    curriculum_path = api_dir / 'content' / 'curriculum.json'
    schema_path = api_dir / 'content' / 'curriculum.schema.json'

    payload = json.loads(curriculum_path.read_text(encoding='utf-8'))
    schema = json.loads(schema_path.read_text(encoding='utf-8'))

    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(payload), key=lambda item: list(item.path))
    if errors:
        details = '\n'.join(
            f"- {'/'.join(str(part) for part in error.path) or '<root>'}: {error.message}"
            for error in errors
        )
        raise SystemExit(f'Curriculum JSON schema validation failed:\n{details}')

    CurriculumDocument.model_validate(payload)
    print(f'Curriculum validation passed for {curriculum_path}')


if __name__ == '__main__':
    main()

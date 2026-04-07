# Medhaksha Edu Hub

A 16-week interactive course app for data analyst, data science, and AI/ML engineer preparation.

## Architecture

```mermaid
graph TD
  Browser[Browser] --> Web[apps/web\nNext.js frontend]
  Web --> API[apps/api\nFastAPI backend]
  API --> DB[(PostgreSQL)]
  API --> Redis[(Redis)]
  API --> OpenAI[(OpenAI API)]
```

## Tech Stack

- Frontend: Next.js, React, TypeScript, Tailwind CSS, Monaco Editor
- Backend: FastAPI, SQLAlchemy, Alembic, Uvicorn
- Data: PostgreSQL, Redis
- Integrations: OpenAI, JWT cookie auth, CSRF protection

## Setup

1. Install dependencies:

	```bash
	npm install
	cd apps/web && npm install
	cd ..\api && python -m pip install -r requirements.txt
	```

2. Copy `.env.example` to your local environment file and set the API, auth, CSRF, and Redis values.

3. Start the application stack:

	```bash
	npm run dev
	```

4. Verify the repo before shipping:

	```bash
	npm run build
	npm run lint
	npm run test
	```

## Root Scripts

- `npm run dev`: starts the API on port 8000 and the web app on port 3000.
- `npm run build`: regenerates `infra/database-schema.sql` and builds the web app.
- `npm run lint`: runs Python syntax checks and web linting.
- `npm run test`: checks migrations, runs backend pytest coverage, and runs frontend component tests.

## Testing

### Test Folder Structure

- `apps/api/tests/conftest.py`: shared fixtures and dependency overrides.
- `apps/api/tests/routes/`: API route tests (auth, courses, quiz, assistant, code execution).
- `apps/web/tests/setupTests.ts`: React Testing Library setup.
- `apps/web/tests/components/`: component tests.

### Backend (Pytest)

1. Install dependencies:

	```bash
	cd apps/api
	python -m pip install -r requirements.txt
	```

2. Run tests with coverage:

	```bash
	python -m pytest
	```

Backend coverage is configured in `apps/api/pytest.ini` with:

- `--cov=app.api.routes`
- `--cov-fail-under=60`

### Frontend (React Testing Library + Vitest)

1. Install dependencies:

	```bash
	cd apps/web
	npm install
	```

2. Run component tests:

	```bash
	npm run test
	```

3. Run with coverage:

	```bash
	npm run test:coverage
	```

Frontend coverage thresholds are defined in `apps/web/vitest.config.ts` with a minimum of 60% lines/functions/statements.

### Mocking Strategy

- External AI service is mocked by monkeypatching assistant route service calls.
- Database is mocked by overriding FastAPI `get_db` dependency with a `MagicMock` session fixture.
- Auth-dependent routes are tested with a mocked current user dependency.

### Included Example Test Suites

- `apps/api/tests/routes/test_auth_routes.py`
- `apps/api/tests/routes/test_courses_routes.py`
- `apps/api/tests/routes/test_quiz_routes.py`
- `apps/api/tests/routes/test_assistant_routes.py`
- `apps/api/tests/routes/test_code_execution_routes.py`
- `apps/web/tests/components/ProgressTracker.test.tsx`
- `apps/web/tests/components/QuizCard.test.tsx`


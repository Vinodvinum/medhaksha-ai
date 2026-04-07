# Migration Plan: Introduce Questions Entity

## Goal
Normalize quiz data by splitting quiz metadata and question records.

## Current State
- `quizzes` table stores a single question directly (`prompt`, `options`, `correct_option`).
- `user_quiz_attempts` stores `question_key` as a string.

## Target State
- `quizzes` stores quiz metadata only (`id`, `lesson_id`, `title`, `created_at`).
- New `questions` table stores question-level data.
- `user_quiz_attempts` stores `question_id` FK and submitted `answer`.

## Zero-Downtime Migration Steps

1. Add new tables/columns (expand phase)
- Create `questions` table.
- Add nullable columns to `user_quiz_attempts`: `question_id`, `answer`.
- Keep legacy columns untouched during this phase.

2. Backfill data
- For each existing row in `quizzes`:
  - Insert into `questions` with fields mapped:
    - `quiz_id = quizzes.id`
    - `question_text = quizzes.prompt`
    - `options = quizzes.options`
    - `correct_answer = quizzes.correct_option`
    - `explanation = quizzes.explanation`
- For each `user_quiz_attempts` row:
  - Resolve `question_id` using old `question_key` and related quiz/question mapping.
  - Fill `answer` with existing payload if available; otherwise set sentinel value (for example `'legacy'`).

3. Deploy app version using new schema
- Roll out backend code that reads/writes `questions` and `question_id`.
- Monitor quiz creation/submission endpoints.

4. Contract phase (cleanup)
- Make `user_quiz_attempts.question_id` and `answer` NOT NULL.
- Drop legacy columns:
  - `quizzes.prompt`
  - `quizzes.options`
  - `quizzes.correct_option`
  - `quizzes.explanation`
  - `user_quiz_attempts.question_key`

5. Add indexes and constraints
- `CREATE INDEX idx_questions_quiz_id ON questions(quiz_id)`
- `CREATE INDEX idx_quiz_attempts_user_question ON user_quiz_attempts(user_id, question_id)`

## Data Validation Checklist
- Compare old quiz count vs new question count.
- Spot-check random submissions to ensure correctness.
- Verify endpoint behavior:
  - `GET /api/quizzes/lessons/{lesson_id}`
  - `POST /api/quizzes/questions`
  - `POST /api/quizzes/submit`

## Rollback Strategy
- Keep old columns until verification completes.
- If rollback needed, route traffic back to previous app version and continue using legacy columns.

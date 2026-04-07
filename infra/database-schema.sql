-- AUTO-GENERATED FROM ALEMBIC MIGRATIONS
-- Source of truth: apps/api/alembic/versions
-- Regenerate with: python apps/api/scripts/generate_schema_sql.py

BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 219f90ba2b20

CREATE TABLE courses (
    id SERIAL NOT NULL, 
    slug VARCHAR(100) NOT NULL, 
    title VARCHAR(200) NOT NULL, 
    description TEXT NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (slug)
);

CREATE INDEX ix_courses_id ON courses (id);

CREATE TABLE users (
    id SERIAL NOT NULL, 
    email VARCHAR(255) NOT NULL, 
    hashed_password VARCHAR(255) NOT NULL, 
    full_name VARCHAR(255) NOT NULL, 
    role VARCHAR(50) NOT NULL, 
    is_active BOOLEAN NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE INDEX ix_users_id ON users (id);

CREATE TABLE course_drafts (
    id SERIAL NOT NULL, 
    author_id INTEGER, 
    title VARCHAR(200) NOT NULL, 
    draft_type VARCHAR(50) NOT NULL, 
    payload_md TEXT NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(author_id) REFERENCES users (id) ON DELETE SET NULL
);

CREATE INDEX ix_course_drafts_id ON course_drafts (id);

CREATE TABLE modules (
    id SERIAL NOT NULL, 
    course_id INTEGER NOT NULL, 
    slug VARCHAR(100) NOT NULL, 
    title VARCHAR(200) NOT NULL, 
    description TEXT NOT NULL, 
    order_index INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
    CONSTRAINT uq_module_course_slug UNIQUE (course_id, slug)
);

CREATE INDEX ix_modules_course_id ON modules (course_id);

CREATE INDEX ix_modules_id ON modules (id);

CREATE TABLE projects (
    id SERIAL NOT NULL, 
    course_id INTEGER NOT NULL, 
    title VARCHAR(200) NOT NULL, 
    description TEXT NOT NULL, 
    rubric_md TEXT NOT NULL, 
    starter_prompt_md TEXT NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE
);

CREATE INDEX ix_projects_course_id ON projects (course_id);

CREATE INDEX ix_projects_id ON projects (id);

CREATE TABLE submissions (
    id SERIAL NOT NULL, 
    user_id INTEGER NOT NULL, 
    course_id INTEGER NOT NULL, 
    project_title VARCHAR(200) NOT NULL, 
    content_url VARCHAR(500) NOT NULL, 
    notes TEXT, 
    status VARCHAR(50) NOT NULL, 
    score INTEGER, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    reviewed_at TIMESTAMP WITH TIME ZONE, 
    PRIMARY KEY (id), 
    FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_submissions_course_id ON submissions (course_id);

CREATE INDEX ix_submissions_user_id ON submissions (user_id);

CREATE INDEX ix_submissions_id ON submissions (id);

CREATE TABLE lessons (
    id SERIAL NOT NULL, 
    module_id INTEGER NOT NULL, 
    slug VARCHAR(120) NOT NULL, 
    title VARCHAR(200) NOT NULL, 
    content_md TEXT NOT NULL, 
    explanation TEXT NOT NULL, 
    code_examples JSON NOT NULL, 
    exercises JSON NOT NULL, 
    expected_output TEXT NOT NULL, 
    lesson_type VARCHAR(50) NOT NULL, 
    order_index INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(module_id) REFERENCES modules (id) ON DELETE CASCADE, 
    CONSTRAINT uq_lesson_module_slug UNIQUE (module_id, slug)
);

CREATE INDEX ix_lessons_module_id ON lessons (module_id);

CREATE INDEX ix_lessons_id ON lessons (id);

CREATE TABLE quizzes (
    id SERIAL NOT NULL, 
    lesson_id INTEGER NOT NULL, 
    title VARCHAR(200) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(lesson_id) REFERENCES lessons (id) ON DELETE CASCADE
);

CREATE INDEX ix_quizzes_lesson_id ON quizzes (lesson_id);

CREATE INDEX ix_quizzes_id ON quizzes (id);

CREATE TABLE user_progress (
    id SERIAL NOT NULL, 
    user_id INTEGER NOT NULL, 
    lesson_id INTEGER NOT NULL, 
    completed BOOLEAN NOT NULL, 
    percentage INTEGER NOT NULL, 
    last_position VARCHAR(120), 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(lesson_id) REFERENCES lessons (id) ON DELETE CASCADE, 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
    CONSTRAINT uq_user_progress UNIQUE (user_id, lesson_id)
);

CREATE INDEX ix_user_progress_lesson_id ON user_progress (lesson_id);

CREATE INDEX ix_user_progress_user_id ON user_progress (user_id);

CREATE INDEX ix_user_progress_id ON user_progress (id);

CREATE TABLE questions (
    id SERIAL NOT NULL, 
    quiz_id INTEGER NOT NULL, 
    question_text TEXT NOT NULL, 
    options JSON NOT NULL, 
    correct_answer VARCHAR(200) NOT NULL, 
    explanation TEXT NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(quiz_id) REFERENCES quizzes (id) ON DELETE CASCADE
);

CREATE INDEX ix_questions_quiz_id ON questions (quiz_id);

CREATE INDEX ix_questions_id ON questions (id);

CREATE TABLE user_quiz_attempts (
    id SERIAL NOT NULL, 
    user_id INTEGER NOT NULL, 
    lesson_id INTEGER NOT NULL, 
    question_id INTEGER NOT NULL, 
    answer VARCHAR(200) NOT NULL, 
    is_correct BOOLEAN NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(lesson_id) REFERENCES lessons (id) ON DELETE CASCADE, 
    FOREIGN KEY(question_id) REFERENCES questions (id) ON DELETE CASCADE, 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_user_quiz_attempts_lesson_id ON user_quiz_attempts (lesson_id);

CREATE INDEX ix_user_quiz_attempts_question_id ON user_quiz_attempts (question_id);

CREATE INDEX ix_user_quiz_attempts_user_id ON user_quiz_attempts (user_id);

CREATE INDEX ix_user_quiz_attempts_id ON user_quiz_attempts (id);

INSERT INTO alembic_version (version_num) VALUES ('219f90ba2b20') RETURNING alembic_version.version_num;

-- Running upgrade 219f90ba2b20 -> 5b0b8b6f0f7d

CREATE TABLE chat_sessions (
    id SERIAL NOT NULL, 
    user_id INTEGER NOT NULL, 
    lesson_id INTEGER, 
    lesson_topic VARCHAR(255) NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(lesson_id) REFERENCES lessons (id) ON DELETE SET NULL, 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_chat_sessions_id ON chat_sessions (id);

CREATE INDEX ix_chat_sessions_user_id ON chat_sessions (user_id);

CREATE INDEX ix_chat_sessions_lesson_id ON chat_sessions (lesson_id);

CREATE TABLE chat_messages (
    id SERIAL NOT NULL, 
    session_id INTEGER NOT NULL, 
    role VARCHAR(20) NOT NULL, 
    mode VARCHAR(20), 
    content TEXT NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(session_id) REFERENCES chat_sessions (id) ON DELETE CASCADE
);

CREATE INDEX ix_chat_messages_id ON chat_messages (id);

CREATE INDEX ix_chat_messages_session_id ON chat_messages (session_id);

CREATE INDEX ix_chat_messages_created_at ON chat_messages (created_at);

UPDATE alembic_version SET version_num='5b0b8b6f0f7d' WHERE alembic_version.version_num = '219f90ba2b20';

-- Running upgrade 5b0b8b6f0f7d -> 8f1c2a7d4b33

CREATE TABLE curriculum_versions (
    id SERIAL NOT NULL, 
    version VARCHAR(50) NOT NULL, 
    checksum VARCHAR(64) NOT NULL, 
    payload_json JSON NOT NULL, 
    is_active BOOLEAN NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    activated_at TIMESTAMP WITH TIME ZONE, 
    PRIMARY KEY (id), 
    UNIQUE (version)
);

CREATE INDEX ix_curriculum_versions_id ON curriculum_versions (id);

CREATE UNIQUE INDEX ix_curriculum_versions_version ON curriculum_versions (version);

CREATE TABLE curriculum_import_logs (
    id SERIAL NOT NULL, 
    version_id INTEGER, 
    action VARCHAR(30) NOT NULL, 
    status VARCHAR(20) NOT NULL, 
    actor VARCHAR(255), 
    message TEXT, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(version_id) REFERENCES curriculum_versions (id) ON DELETE SET NULL
);

CREATE INDEX ix_curriculum_import_logs_id ON curriculum_import_logs (id);

CREATE INDEX ix_curriculum_import_logs_version_id ON curriculum_import_logs (version_id);

CREATE INDEX ix_curriculum_import_logs_action ON curriculum_import_logs (action);

UPDATE alembic_version SET version_num='8f1c2a7d4b33' WHERE alembic_version.version_num = '5b0b8b6f0f7d';

COMMIT;


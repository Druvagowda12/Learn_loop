-- LearnLoop Supabase PostgreSQL Migration Script
-- Adds user_activity_logs, updates certificates, and adds time_taken_seconds to quiz attempts.

-- 1. Add time_taken_seconds to attempts and quiz_attempts
ALTER TABLE attempts
  ADD COLUMN IF NOT EXISTS time_taken_seconds INTEGER;

ALTER TABLE quiz_attempts
  ADD COLUMN IF NOT EXISTS time_taken_seconds INTEGER;

-- 2. Create user_activity_logs table for /admin tracking
CREATE TABLE IF NOT EXISTS user_activity_logs (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  action_type VARCHAR(40) NOT NULL,
  subject VARCHAR(120),
  topic VARCHAR(150),
  duration_seconds INTEGER NOT NULL DEFAULT 0,
  timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_user_activity_logs_user_id ON user_activity_logs(user_id);
CREATE INDEX IF NOT EXISTS ix_user_activity_logs_action_type ON user_activity_logs(action_type);
CREATE INDEX IF NOT EXISTS ix_user_activity_logs_timestamp ON user_activity_logs(timestamp);

-- 3. Ensure certificates table supports subject-level completion certificates
CREATE TABLE IF NOT EXISTS certificates (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  course_id INTEGER REFERENCES courses(id) ON DELETE SET NULL,
  subject_id INTEGER REFERENCES subjects(id) ON DELETE SET NULL,
  subject_name VARCHAR(150),
  certificate_id VARCHAR(64) UNIQUE,
  issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  cert_uuid VARCHAR(36) NOT NULL UNIQUE
);

ALTER TABLE certificates
  ALTER COLUMN course_id DROP NOT NULL;

ALTER TABLE certificates
  ADD COLUMN IF NOT EXISTS subject_id INTEGER REFERENCES subjects(id) ON DELETE SET NULL;

ALTER TABLE certificates
  ADD COLUMN IF NOT EXISTS subject_name VARCHAR(150);

ALTER TABLE certificates
  ADD COLUMN IF NOT EXISTS certificate_id VARCHAR(64);

ALTER TABLE certificates
  ADD COLUMN IF NOT EXISTS issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP;

CREATE UNIQUE INDEX IF NOT EXISTS ix_certificates_certificate_id ON certificates(certificate_id);

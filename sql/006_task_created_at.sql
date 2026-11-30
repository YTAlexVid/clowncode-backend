-- PostgreSQL databases created before full-text search was introduced.
-- Leave the creation date of existing tasks unknown.
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ;
ALTER TABLE tasks ALTER COLUMN created_at SET DEFAULT CURRENT_TIMESTAMP;

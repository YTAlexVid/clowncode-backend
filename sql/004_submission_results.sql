CREATE TABLE IF NOT EXISTS submission_results (
    id SERIAL PRIMARY KEY,
    submission_id INTEGER NOT NULL REFERENCES submissions(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    passed BOOLEAN NOT NULL,
    expected TEXT NOT NULL,
    actual TEXT NOT NULL,
    runtime_ms INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_submission_results_submission_id ON submission_results(submission_id);

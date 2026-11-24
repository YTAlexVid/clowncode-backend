-- Apply once to an existing PostgreSQL installation before starting the updated server.
ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(20) NOT NULL DEFAULT 'user';

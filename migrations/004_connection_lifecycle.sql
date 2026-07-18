PRAGMA foreign_keys = ON;

ALTER TABLE connection_requests ADD COLUMN expires_at TEXT;
ALTER TABLE connection_requests ADD COLUMN withdrawn_at TEXT;
ALTER TABLE connection_requests ADD COLUMN converted_at TEXT;
ALTER TABLE connection_requests ADD COLUMN converted_team_id TEXT REFERENCES teams(id) ON DELETE SET NULL;

CREATE INDEX IF NOT EXISTS idx_connection_requests_status_expiry
    ON connection_requests(status, expires_at);

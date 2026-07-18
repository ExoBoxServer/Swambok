PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS opportunity_raw_payloads (
    id TEXT PRIMARY KEY,
    opportunity_id TEXT NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    source TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    received_at TEXT NOT NULL,
    fixture_backed INTEGER NOT NULL DEFAULT 0,
    UNIQUE(opportunity_id, content_hash)
);

CREATE TABLE IF NOT EXISTS profile_field_visibility (
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    field_name TEXT NOT NULL,
    visibility TEXT NOT NULL CHECK (visibility IN ('public','connected','pursuit-team','organization-only','private')),
    updated_at TEXT NOT NULL,
    PRIMARY KEY (profile_id, field_name)
);

CREATE TABLE IF NOT EXISTS reported_profiles (
    id TEXT PRIMARY KEY,
    reporter_user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    reviewed_by_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL,
    reviewed_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_raw_payload_opportunity ON opportunity_raw_payloads(opportunity_id, received_at DESC);
CREATE INDEX IF NOT EXISTS idx_reported_profiles_status ON reported_profiles(status, created_at DESC);

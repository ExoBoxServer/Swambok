PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS capability_concepts (
    id TEXT PRIMARY KEY,
    canonical_name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    parent_id TEXT REFERENCES capability_concepts(id) ON DELETE SET NULL,
    related_technologies_json TEXT NOT NULL DEFAULT '[]',
    naics_json TEXT NOT NULL DEFAULT '[]',
    psc_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS capability_aliases (
    alias TEXT PRIMARY KEY COLLATE NOCASE,
    capability_id TEXT NOT NULL REFERENCES capability_concepts(id) ON DELETE CASCADE,
    equivalence TEXT NOT NULL DEFAULT 'alias' CHECK (equivalence IN ('alias','related')),
    source TEXT NOT NULL DEFAULT 'curated'
);

CREATE TABLE IF NOT EXISTS profile_capabilities (
    id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    capability_id TEXT NOT NULL REFERENCES capability_concepts(id) ON DELETE CASCADE,
    original_text TEXT NOT NULL,
    proficiency TEXT NOT NULL DEFAULT 'working',
    fact_status TEXT NOT NULL DEFAULT 'user-entered',
    verification_state TEXT NOT NULL DEFAULT 'unverified',
    source TEXT NOT NULL DEFAULT 'profile',
    evidence_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(profile_id, capability_id, original_text)
);

CREATE TABLE IF NOT EXISTS profile_fact_candidates (
    id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    field_name TEXT NOT NULL,
    original_text TEXT NOT NULL,
    normalized_value_json TEXT NOT NULL,
    fact_status TEXT NOT NULL DEFAULT 'ai-inferred',
    confidence INTEGER NOT NULL DEFAULT 50 CHECK (confidence BETWEEN 0 AND 100),
    source TEXT NOT NULL,
    confirmed_by_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    confirmed_at TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_documents (
    id TEXT PRIMARY KEY,
    opportunity_id TEXT NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    source_url TEXT,
    media_type TEXT NOT NULL DEFAULT 'text/plain',
    content_hash TEXT NOT NULL,
    safe_text TEXT NOT NULL DEFAULT '',
    fixture_backed INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS opportunity_requirements (
    id TEXT PRIMARY KEY,
    opportunity_id TEXT NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    capability_id TEXT REFERENCES capability_concepts(id) ON DELETE SET NULL,
    requirement_type TEXT NOT NULL DEFAULT 'capability',
    requirement_text TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    mandatory INTEGER NOT NULL DEFAULT 0,
    source_location TEXT NOT NULL,
    source_document_id TEXT REFERENCES source_documents(id) ON DELETE SET NULL,
    confidence INTEGER NOT NULL CHECK (confidence BETWEEN 0 AND 100),
    extraction_method TEXT NOT NULL,
    confirmation_state TEXT NOT NULL DEFAULT 'source-derived',
    source_passage TEXT NOT NULL DEFAULT '',
    version INTEGER NOT NULL DEFAULT 1,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(opportunity_id, normalized_name, source_location, version)
);

CREATE TABLE IF NOT EXISTS opportunity_amendments (
    id TEXT PRIMARY KEY,
    opportunity_id TEXT NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    sequence INTEGER NOT NULL,
    source_updated_at TEXT,
    changed_fields_json TEXT NOT NULL,
    previous_hash TEXT NOT NULL,
    current_hash TEXT NOT NULL,
    summary TEXT NOT NULL,
    deadline_changed INTEGER NOT NULL DEFAULT 0,
    requirements_changed INTEGER NOT NULL DEFAULT 0,
    requires_human_review INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    UNIQUE(opportunity_id, sequence)
);

ALTER TABLE source_runs ADD COLUMN records_received INTEGER NOT NULL DEFAULT 0;
ALTER TABLE source_runs ADD COLUMN records_accepted INTEGER NOT NULL DEFAULT 0;
ALTER TABLE source_runs ADD COLUMN records_rejected INTEGER NOT NULL DEFAULT 0;
ALTER TABLE source_runs ADD COLUMN duplicate_count INTEGER NOT NULL DEFAULT 0;
ALTER TABLE source_runs ADD COLUMN schema_failures INTEGER NOT NULL DEFAULT 0;
ALTER TABLE source_runs ADD COLUMN stale_count INTEGER NOT NULL DEFAULT 0;

ALTER TABLE evaluations ADD COLUMN readiness_score INTEGER NOT NULL DEFAULT 0;
ALTER TABLE evaluations ADD COLUMN eligibility_state TEXT NOT NULL DEFAULT 'unknown';
ALTER TABLE evaluations ADD COLUMN stale INTEGER NOT NULL DEFAULT 0;

CREATE TABLE IF NOT EXISTS pursuit_requirements (
    id TEXT PRIMARY KEY,
    pursuit_id TEXT NOT NULL REFERENCES pursuits(id) ON DELETE CASCADE,
    requirement_id TEXT NOT NULL REFERENCES opportunity_requirements(id) ON DELETE CASCADE,
    assigned_profile_id TEXT REFERENCES profiles(id) ON DELETE SET NULL,
    status TEXT NOT NULL DEFAULT 'unreviewed',
    satisfied_by_profile_id TEXT REFERENCES profiles(id) ON DELETE SET NULL,
    supporting_artifact TEXT NOT NULL DEFAULT '',
    due_date TEXT,
    risk_level TEXT NOT NULL DEFAULT 'medium',
    reviewer_confirmed INTEGER NOT NULL DEFAULT 0,
    reviewer_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(pursuit_id, requirement_id)
);

CREATE TABLE IF NOT EXISTS pursuit_risks (
    id TEXT PRIMARY KEY,
    pursuit_id TEXT NOT NULL REFERENCES pursuits(id) ON DELETE CASCADE,
    risk TEXT NOT NULL,
    likelihood TEXT NOT NULL DEFAULT 'medium',
    impact TEXT NOT NULL DEFAULT 'medium',
    mitigation TEXT NOT NULL DEFAULT '',
    owner_profile_id TEXT REFERENCES profiles(id) ON DELETE SET NULL,
    status TEXT NOT NULL DEFAULT 'open',
    evidence TEXT NOT NULL DEFAULT '',
    review_date TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pursuit_checkpoints (
    id TEXT PRIMARY KEY,
    pursuit_id TEXT NOT NULL REFERENCES pursuits(id) ON DELETE CASCADE,
    checkpoint TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    human_required INTEGER NOT NULL DEFAULT 1,
    completed_by_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    completed_at TEXT,
    created_at TEXT NOT NULL,
    UNIQUE(pursuit_id, checkpoint)
);

ALTER TABLE pursuit_tasks ADD COLUMN description TEXT NOT NULL DEFAULT '';
ALTER TABLE pursuit_tasks ADD COLUMN status TEXT NOT NULL DEFAULT 'open';
ALTER TABLE pursuit_tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium';
ALTER TABLE pursuit_tasks ADD COLUMN requirement_id TEXT REFERENCES opportunity_requirements(id) ON DELETE SET NULL;
ALTER TABLE pursuit_tasks ADD COLUMN blocking_task_id TEXT REFERENCES pursuit_tasks(id) ON DELETE SET NULL;
ALTER TABLE pursuit_tasks ADD COLUMN updated_at TEXT;

CREATE TABLE IF NOT EXISTS pursuit_contacts (
    id TEXT PRIMARY KEY,
    pursuit_id TEXT NOT NULL REFERENCES pursuits(id) ON DELETE CASCADE,
    contact_type TEXT NOT NULL,
    display_name TEXT NOT NULL,
    organization TEXT NOT NULL DEFAULT '',
    public_details TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL,
    follow_up_date TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pursuit_questions (
    id TEXT PRIMARY KEY,
    pursuit_id TEXT NOT NULL REFERENCES pursuits(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    answer TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT 'human',
    status TEXT NOT NULL DEFAULT 'open',
    follow_up_date TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS watches (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    owner_user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    watch_type TEXT NOT NULL,
    target_value TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    UNIQUE(organization_id, owner_user_id, watch_type, target_value)
);

CREATE TABLE IF NOT EXISTS notifications (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id TEXT REFERENCES users(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    object_type TEXT NOT NULL,
    object_id TEXT NOT NULL,
    read_at TEXT,
    fixture_backed INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS preference_profiles (
    organization_id TEXT PRIMARY KEY REFERENCES organizations(id) ON DELETE CASCADE,
    explicit_json TEXT NOT NULL DEFAULT '{}',
    inferred_json TEXT NOT NULL DEFAULT '{}',
    support_json TEXT NOT NULL DEFAULT '[]',
    confidence INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS capture_briefs (
    id TEXT PRIMARY KEY,
    pursuit_id TEXT NOT NULL REFERENCES pursuits(id) ON DELETE CASCADE,
    content_markdown TEXT NOT NULL,
    evidence_json TEXT NOT NULL,
    generated_by TEXT NOT NULL,
    human_approved INTEGER NOT NULL DEFAULT 0,
    approved_by_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS feature_flags (
    name TEXT PRIMARY KEY,
    enabled INTEGER NOT NULL DEFAULT 0,
    description TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS login_attempts (
    id TEXT PRIMARY KEY,
    identity_hash TEXT NOT NULL,
    successful INTEGER NOT NULL,
    attempted_at TEXT NOT NULL
);

ALTER TABLE audit_events ADD COLUMN previous_hash TEXT;
ALTER TABLE audit_events ADD COLUMN event_hash TEXT;

CREATE INDEX IF NOT EXISTS idx_profile_capabilities_profile ON profile_capabilities(profile_id);
CREATE INDEX IF NOT EXISTS idx_requirements_opportunity ON opportunity_requirements(opportunity_id, active);
CREATE INDEX IF NOT EXISTS idx_amendments_opportunity ON opportunity_amendments(opportunity_id, sequence DESC);
CREATE INDEX IF NOT EXISTS idx_pursuit_requirements_pursuit ON pursuit_requirements(pursuit_id, status);
CREATE INDEX IF NOT EXISTS idx_pursuit_risks_pursuit ON pursuit_risks(pursuit_id, status);
CREATE INDEX IF NOT EXISTS idx_notifications_org ON notifications(organization_id, read_at, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_login_attempts_identity ON login_attempts(identity_hash, attempted_at DESC);

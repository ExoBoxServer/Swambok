PRAGMA foreign_keys = ON;

ALTER TABLE opportunities ADD COLUMN family TEXT NOT NULL DEFAULT 'PROCUREMENT';
ALTER TABLE opportunities ADD COLUMN subtype TEXT NOT NULL DEFAULT 'OTHER';
ALTER TABLE opportunities ADD COLUMN classification_version TEXT NOT NULL DEFAULT 'taxonomy-1.0';

UPDATE opportunities SET family='GRANT' WHERE kind='grant';
UPDATE opportunities SET family='COLLABORATION' WHERE kind='teaming';
UPDATE opportunities SET subtype=CASE
    WHEN kind='grant' THEN 'DISCRETIONARY_GRANT'
    WHEN kind='teaming' THEN 'TEAMING_REQUEST'
    ELSE 'OTHER'
END;

ALTER TABLE sessions ADD COLUMN active_lane TEXT NOT NULL DEFAULT 'PROCUREMENT';
ALTER TABLE sessions ADD COLUMN active_organization_id TEXT REFERENCES organizations(id) ON DELETE SET NULL;
UPDATE sessions SET active_organization_id=(
    SELECT organization_id FROM memberships WHERE memberships.user_id=sessions.user_id
    ORDER BY CASE role WHEN 'owner' THEN 0 ELSE 1 END, organization_id LIMIT 1
);
ALTER TABLE pursuits ADD COLUMN lane TEXT NOT NULL DEFAULT 'PROCUREMENT';
ALTER TABLE pursuits ADD COLUMN workflow_state TEXT NOT NULL DEFAULT 'DISCOVERY';
ALTER TABLE pursuits ADD COLUMN workflow_version TEXT NOT NULL DEFAULT 'workflow-1.0';

CREATE TABLE organization_lanes (
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    lane TEXT NOT NULL CHECK (lane IN ('PROCUREMENT','GRANT','SBA_PROGRAM','COLLABORATION')),
    active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0,1)),
    settings_json TEXT NOT NULL DEFAULT '{}',
    activated_by_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    activated_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (organization_id, lane)
);

CREATE TABLE profile_lane_extensions (
    profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    lane TEXT NOT NULL CHECK (lane IN ('PROCUREMENT','GRANT','SBA_PROGRAM','COLLABORATION')),
    public_details_json TEXT NOT NULL DEFAULT '{}',
    private_details_json TEXT NOT NULL DEFAULT '{}',
    completeness INTEGER NOT NULL DEFAULT 0 CHECK (completeness BETWEEN 0 AND 100),
    updated_by_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (profile_id, lane)
);

CREATE TABLE match_records (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    opportunity_id TEXT NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    primary_profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    candidate_profile_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    recommendation TEXT NOT NULL CHECK (recommendation IN ('STRONG_MATCH','POSSIBLE_MATCH','REVIEW','NO_MATCH')),
    fit_score INTEGER NOT NULL CHECK (fit_score BETWEEN 0 AND 100),
    confidence_score INTEGER NOT NULL CHECK (confidence_score BETWEEN 0 AND 100),
    readiness_score INTEGER NOT NULL CHECK (readiness_score BETWEEN 0 AND 100),
    match_json TEXT NOT NULL,
    matching_rule_version TEXT NOT NULL,
    ontology_version TEXT NOT NULL,
    evaluation_version TEXT NOT NULL,
    model_version TEXT NOT NULL,
    source_data_version TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(organization_id, opportunity_id, primary_profile_id, candidate_profile_id, input_hash)
);

CREATE TABLE match_feedback (
    id TEXT PRIMARY KEY,
    match_record_id TEXT NOT NULL REFERENCES match_records(id) ON DELETE CASCADE,
    actor_user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    feedback_type TEXT NOT NULL CHECK (feedback_type IN ('REJECT_REASON','FALSE_POSITIVE','MISSED_CAPABILITY','PREFERENCE_CHANGE','REQUEST_REEVALUATION')),
    reason TEXT NOT NULL,
    proposed_fact_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);

CREATE TABLE sba_program_engagements (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    opportunity_id TEXT NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    owner_user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'DISCOVERED' CHECK (status IN ('DISCOVERED','ELIGIBILITY_REVIEW','DOCUMENTATION_NEEDED','READY_TO_ENGAGE','IN_PROGRESS','COMPLETED','DECLINED','INELIGIBLE')),
    missing_information_json TEXT NOT NULL DEFAULT '[]',
    preparation_steps_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(organization_id, opportunity_id)
);

CREATE TABLE workflow_transition_events (
    id TEXT PRIMARY KEY,
    organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    object_type TEXT NOT NULL,
    object_id TEXT NOT NULL,
    from_state TEXT NOT NULL,
    to_state TEXT NOT NULL,
    actor_user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lane TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE UNIQUE INDEX idx_profiles_one_org_profile ON profiles(organization_id) WHERE profile_type='organization';
CREATE UNIQUE INDEX idx_connections_one_active
    ON connection_requests(requester_organization_id,target_profile_id,COALESCE(opportunity_id,''))
    WHERE status IN ('pending','accepted');
CREATE INDEX idx_opportunities_family_subtype ON opportunities(family,subtype,status);
CREATE INDEX idx_match_records_opportunity ON match_records(organization_id,opportunity_id,created_at DESC);
CREATE INDEX idx_workflow_events_object ON workflow_transition_events(object_type,object_id,created_at DESC);

CREATE TRIGGER validate_opportunity_taxonomy_insert BEFORE INSERT ON opportunities
WHEN NEW.family NOT IN ('PROCUREMENT','GRANT','SBA_PROGRAM','COLLABORATION')
BEGIN SELECT RAISE(ABORT,'invalid opportunity family'); END;

CREATE TRIGGER validate_opportunity_taxonomy_update BEFORE UPDATE OF family ON opportunities
WHEN NEW.family NOT IN ('PROCUREMENT','GRANT','SBA_PROGRAM','COLLABORATION')
BEGIN SELECT RAISE(ABORT,'invalid opportunity family'); END;

CREATE TRIGGER validate_decision_action_insert BEFORE INSERT ON decisions
WHEN NEW.action NOT IN ('PASS','SAVE','REVIEW','PURSUE','TEAM_UP')
BEGIN SELECT RAISE(ABORT,'invalid opportunity decision'); END;

CREATE TRIGGER validate_requirement_state_update BEFORE UPDATE OF status ON pursuit_requirements
WHEN NEW.status NOT IN ('unreviewed','understood','satisfied','partially satisfied','blocked','unknown','not applicable')
BEGIN SELECT RAISE(ABORT,'invalid requirement state'); END;

CREATE TRIGGER validate_connection_transition BEFORE UPDATE OF status ON connection_requests
WHEN NOT (
    OLD.status=NEW.status OR
    (OLD.status='pending' AND NEW.status IN ('accepted','declined','withdrawn','expired')) OR
    (OLD.status='accepted' AND NEW.status='converted-to-pursuit')
)
BEGIN SELECT RAISE(ABORT,'invalid connection transition'); END;

CREATE TRIGGER validate_pursuit_workflow_insert BEFORE INSERT ON pursuits
WHEN NEW.workflow_state NOT IN ('DISCOVERY','ELIGIBILITY_REVIEW','TEAMING','REQUIREMENTS_REVIEW','GO_NO_GO','GO','NO_GO','PREPARATION','READY','SUBMITTED','AWARDED','LOST','WITHDRAWN')
BEGIN SELECT RAISE(ABORT,'invalid pursuit workflow state'); END;

CREATE TRIGGER validate_pursuit_workflow_update BEFORE UPDATE OF workflow_state ON pursuits
WHEN NOT (
    OLD.workflow_state=NEW.workflow_state OR
    (OLD.workflow_state='DISCOVERY' AND NEW.workflow_state IN ('ELIGIBILITY_REVIEW','WITHDRAWN')) OR
    (OLD.workflow_state='ELIGIBILITY_REVIEW' AND NEW.workflow_state IN ('TEAMING','REQUIREMENTS_REVIEW','NO_GO','WITHDRAWN')) OR
    (OLD.workflow_state='TEAMING' AND NEW.workflow_state IN ('REQUIREMENTS_REVIEW','NO_GO','WITHDRAWN')) OR
    (OLD.workflow_state='REQUIREMENTS_REVIEW' AND NEW.workflow_state IN ('GO_NO_GO','TEAMING','WITHDRAWN')) OR
    (OLD.workflow_state='GO_NO_GO' AND NEW.workflow_state IN ('GO','NO_GO','WITHDRAWN')) OR
    (OLD.workflow_state='GO' AND NEW.workflow_state IN ('PREPARATION','WITHDRAWN')) OR
    (OLD.workflow_state='PREPARATION' AND NEW.workflow_state IN ('READY','WITHDRAWN')) OR
    (OLD.workflow_state='READY' AND NEW.workflow_state IN ('SUBMITTED','PREPARATION','WITHDRAWN')) OR
    (OLD.workflow_state='SUBMITTED' AND NEW.workflow_state IN ('AWARDED','LOST','WITHDRAWN'))
)
BEGIN SELECT RAISE(ABORT,'invalid pursuit workflow transition'); END;

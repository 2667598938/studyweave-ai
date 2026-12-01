-- 03A candidate DDL; MySQL 8.0.16+; apply after R2/Owner in test only.
-- Service verifies same-source pointer, state transitions and cross-table invariants. No production migration.

CREATE TABLE `kg_source_items` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  identity_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  kind ENUM('HTTPS','GIT_FILE','MANUAL_UPLOAD','ORIGINAL') NOT NULL,
  title VARCHAR(255) NOT NULL,
  locator VARCHAR(2048) NOT NULL,
  repo_commit VARCHAR(64) NULL,
  repo_path VARCHAR(1024) NULL,
  creator_label VARCHAR(255) NULL,
  created_by CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_kg_identity (identity_hash),
  FOREIGN KEY (created_by) REFERENCES `users`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_rights_revisions` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  source_item_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  revision BIGINT UNSIGNED NOT NULL,
  expected_epoch BIGINT UNSIGNED NOT NULL,
  license_code VARCHAR(80) NOT NULL,
  evidence_ref VARCHAR(512) NOT NULL,
  evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  attribution TEXT NOT NULL,
  obligation_notes TEXT NOT NULL,
  scope_locator VARCHAR(2048) NOT NULL,
  valid_from DATETIME(6) NOT NULL,
  valid_until DATETIME(6) NULL,
  change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  payload_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  UNIQUE KEY uq_kg_rights_revision (source_item_id,revision),
  UNIQUE KEY uq_kg_rights_change (change_id),
  CHECK (valid_until IS NULL OR valid_until > valid_from),
  FOREIGN KEY (source_item_id) REFERENCES `kg_source_items`(id),
  FOREIGN KEY (change_id) REFERENCES `owner_change_requests`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_rights_permissions` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  rights_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  purpose ENUM('FETCH','STORE','PARSE','INDEX','DISPLAY','QUOTE','DERIVE','EXTERNAL_AI','TRAIN','EXPORT','OFFLINE','PUBLISH') NOT NULL,
  decision ENUM('ALLOW','DENY','UNKNOWN') NOT NULL,
  territories JSON NOT NULL,
  recipient_classes JSON NOT NULL,
  obligation_verified BOOLEAN NOT NULL DEFAULT FALSE,
  rationale VARCHAR(1000) NOT NULL,
  UNIQUE KEY uq_kg_use (rights_revision_id,purpose),
  FOREIGN KEY (rights_revision_id) REFERENCES `kg_rights_revisions`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_fetch_policies` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  source_item_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  rights_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  rights_epoch BIGINT UNSIGNED NOT NULL,
  revision BIGINT UNSIGNED NOT NULL,
  method ENUM('HTTPS','GIT_FILE','MANUAL_UPLOAD','ORIGINAL') NOT NULL,
  approved_host VARCHAR(253) NULL,
  approved_path VARCHAR(2048) NULL,
  robots_evidence_ref VARCHAR(512) NULL,
  access_terms_ref VARCHAR(512) NOT NULL,
  max_bytes BIGINT UNSIGNED NOT NULL,
  min_interval_seconds INT UNSIGNED NOT NULL,
  max_concurrency SMALLINT UNSIGNED NOT NULL,
  timeout_seconds INT UNSIGNED NOT NULL,
  media_types JSON NOT NULL,
  change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  payload_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  UNIQUE KEY uq_kg_fetch_rev (source_item_id,revision),
  UNIQUE KEY uq_kg_fetch_change (change_id),
  CHECK (max_bytes>0 AND min_interval_seconds>0 AND max_concurrency>0 AND timeout_seconds>0),
  FOREIGN KEY (source_item_id) REFERENCES `kg_source_items`(id),
  FOREIGN KEY (rights_revision_id) REFERENCES `kg_rights_revisions`(id),
  FOREIGN KEY (change_id) REFERENCES `owner_change_requests`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_rights_heads` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  source_item_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  current_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  active_fetch_policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  epoch BIGINT UNSIGNED NOT NULL DEFAULT 1,
  control_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  state ENUM('BLOCKED','ACTIVE') NOT NULL DEFAULT 'BLOCKED',
  fetch_paused BOOLEAN NOT NULL DEFAULT TRUE,
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_kg_rights_head (source_item_id),
  CHECK (state<>'ACTIVE' OR current_revision_id IS NOT NULL),
  FOREIGN KEY (source_item_id) REFERENCES `kg_source_items`(id),
  FOREIGN KEY (current_revision_id) REFERENCES `kg_rights_revisions`(id),
  FOREIGN KEY (active_fetch_policy_id) REFERENCES `kg_fetch_policies`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_source_snapshots` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  source_item_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  source_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  capture_rights_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  capture_epoch BIGINT UNSIGNED NOT NULL,
  sha256 CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  object_key VARCHAR(512) NOT NULL,
  media_type VARCHAR(120) NOT NULL,
  byte_size BIGINT UNSIGNED NOT NULL,
  remote_revision VARCHAR(255) NULL,
  scan_status ENUM('PENDING','PASS','FAIL','UNKNOWN') NOT NULL DEFAULT 'PENDING',
  state ENUM('QUARANTINED','READY','BLOCKED') NOT NULL DEFAULT 'QUARANTINED',
  scan_engine_version VARCHAR(100) NULL,
  scan_evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  review_change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  reviewed_epoch BIGINT UNSIGNED NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_kg_snapshot_hash (source_item_id,sha256),
  UNIQUE KEY uq_kg_registry (source_id),
  CHECK (state<>'READY' OR (scan_status='PASS' AND review_change_id IS NOT NULL AND reviewed_epoch IS NOT NULL)),
  FOREIGN KEY (source_item_id) REFERENCES `kg_source_items`(id),
  FOREIGN KEY (source_id) REFERENCES `source_registry`(id),
  FOREIGN KEY (capture_rights_revision_id) REFERENCES `kg_rights_revisions`(id),
  FOREIGN KEY (review_change_id) REFERENCES `owner_change_requests`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_ingest_jobs` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  source_item_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  rights_epoch BIGINT UNSIGNED NOT NULL,
  requester_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  request_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  state ENUM('QUEUED','LEASED','COMMITTED','FAILED','CANCELLED') NOT NULL DEFAULT 'QUEUED',
  fence BIGINT UNSIGNED NOT NULL DEFAULT 0,
  lease_owner VARCHAR(128) NULL,
  lease_until DATETIME(6) NULL,
  not_before DATETIME(6) NOT NULL,
  attempt INT UNSIGNED NOT NULL DEFAULT 0,
  snapshot_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  error_code VARCHAR(80) NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  KEY ix_kg_job_claim (state,not_before,lease_until),
  CHECK (state<>'COMMITTED' OR snapshot_id IS NOT NULL),
  FOREIGN KEY (source_item_id) REFERENCES `kg_source_items`(id),
  FOREIGN KEY (policy_id) REFERENCES `kg_fetch_policies`(id),
  FOREIGN KEY (requester_id) REFERENCES `users`(id),
  FOREIGN KEY (snapshot_id) REFERENCES `kg_source_snapshots`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_ingest_attempts` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  job_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  fence BIGINT UNSIGNED NOT NULL,
  worker_id VARCHAR(128) NOT NULL,
  started_at DATETIME(6) NOT NULL,
  finished_at DATETIME(6) NULL,
  outcome VARCHAR(32) NOT NULL,
  temp_object_key VARCHAR(512) NULL,
  object_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  bytes_received BIGINT UNSIGNED NOT NULL DEFAULT 0,
  error_code VARCHAR(80) NULL,
  UNIQUE KEY uq_kg_attempt (job_id,fence),
  FOREIGN KEY (job_id) REFERENCES `kg_ingest_jobs`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_artifact_manifests` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  artifact_type ENUM('KNOWLEDGE_VERSION','QUESTION_VERSION','SCENE_VERSION','VISUAL_ASSET','SYLLABUS_RELEASE','GRAPH_EDGE','EVAL_DATASET','RAG_CHUNK','CACHE_ENTRY','EXPORT_PACKAGE','AI_DRAFT') NOT NULL,
  artifact_ref VARCHAR(160) NOT NULL,
  artifact_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  coverage_state ENUM('DRAFT','REVIEWED','BLOCKED') NOT NULL DEFAULT 'DRAFT',
  review_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_kg_manifest (artifact_type,artifact_ref,manifest_hash),
  CHECK (coverage_state<>'REVIEWED' OR review_id IS NOT NULL),
  FOREIGN KEY (review_id) REFERENCES `review_records`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_artifact_dependencies` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  manifest_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  snapshot_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  reviewed_epoch BIGINT UNSIGNED NOT NULL,
  claim_key VARCHAR(100) NOT NULL,
  locator VARCHAR(255) NOT NULL,
  required_purpose ENUM('DISPLAY','QUOTE','DERIVE','INDEX','EXTERNAL_AI','TRAIN','EXPORT','OFFLINE','PUBLISH','STORE','PARSE') NOT NULL,
  obligation_note VARCHAR(1000) NOT NULL,
  UNIQUE KEY uq_kg_dep (manifest_id,snapshot_id,claim_key,required_purpose,locator),
  KEY ix_kg_dep_reverse (snapshot_id,manifest_id),
  FOREIGN KEY (manifest_id) REFERENCES `kg_artifact_manifests`(id),
  FOREIGN KEY (snapshot_id) REFERENCES `kg_source_snapshots`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_syllabus_releases` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  scope_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  subject_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  exam_year SMALLINT UNSIGNED NOT NULL,
  institution_code VARCHAR(64) NOT NULL,
  exam_code VARCHAR(32) NOT NULL,
  program_scope VARCHAR(128) NOT NULL,
  revision BIGINT UNSIGNED NOT NULL,
  source_snapshot_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  official_published_at DATETIME(6) NULL,
  content_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  state ENUM('DRAFT','PUBLISHED','SUPERSEDED','BLOCKED') NOT NULL DEFAULT 'DRAFT',
  change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  UNIQUE KEY uq_kg_syllabus_rev (scope_hash,revision),
  FOREIGN KEY (subject_id) REFERENCES `subjects`(id),
  FOREIGN KEY (source_snapshot_id) REFERENCES `kg_source_snapshots`(id),
  FOREIGN KEY (change_id) REFERENCES `owner_change_requests`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_syllabus_release_items` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  release_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  knowledge_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  scope_status ENUM('INCLUDED','EXCLUDED','UNCERTAIN') NOT NULL,
  locator VARCHAR(255) NOT NULL,
  scope_note VARCHAR(1000) NOT NULL,
  UNIQUE KEY uq_kg_syllabus_item (release_id,knowledge_id),
  FOREIGN KEY (release_id) REFERENCES `kg_syllabus_releases`(id),
  FOREIGN KEY (knowledge_id) REFERENCES `knowledge_points`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_syllabus_heads` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  scope_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  current_release_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_kg_syllabus_head (scope_hash),
  FOREIGN KEY (current_release_id) REFERENCES `kg_syllabus_releases`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_rights_incidents` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  source_item_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  actor_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  scope ENUM('FETCH_ONLY','ALL') NOT NULL,
  reason_code VARCHAR(80) NOT NULL,
  reason VARCHAR(1000) NOT NULL,
  evidence_ref VARCHAR(512) NULL,
  old_epoch BIGINT UNSIGNED NOT NULL,
  new_epoch BIGINT UNSIGNED NOT NULL,
  old_control_version BIGINT UNSIGNED NOT NULL,
  new_control_version BIGINT UNSIGNED NOT NULL,
  state ENUM('OPEN','INVESTIGATING','CLEANUP_PENDING','CLOSED') NOT NULL DEFAULT 'OPEN',
  UNIQUE KEY uq_kg_incident_control (source_item_id,new_control_version),
  CHECK (new_control_version>old_control_version AND new_epoch>=old_epoch),
  FOREIGN KEY (source_item_id) REFERENCES `kg_source_items`(id),
  FOREIGN KEY (actor_id) REFERENCES `users`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_cleanup_tasks` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  incident_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  consumer VARCHAR(64) NOT NULL,
  artifact_ref VARCHAR(160) NOT NULL,
  target_epoch BIGINT UNSIGNED NOT NULL,
  state ENUM('PENDING','ACKED','FAILED','NOT_APPLICABLE') NOT NULL DEFAULT 'PENDING',
  attempt INT UNSIGNED NOT NULL DEFAULT 0,
  receipt_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  last_error VARCHAR(80) NULL,
  UNIQUE KEY uq_kg_cleanup (incident_id,consumer,artifact_ref),
  KEY ix_kg_cleanup_state (state,created_at),
  FOREIGN KEY (incident_id) REFERENCES `kg_rights_incidents`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_topic_candidates` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  scope_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  subject_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  exam_year SMALLINT UNSIGNED NOT NULL,
  institution_code VARCHAR(64) NOT NULL,
  exam_code VARCHAR(32) NOT NULL,
  program_scope VARCHAR(128) NOT NULL,
  candidate_key VARCHAR(120) NOT NULL,
  concept_label VARCHAR(255) NOT NULL,
  independent_note VARCHAR(1000) NOT NULL,
  canonical_knowledge_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  state ENUM('DISCOVERED','REVIEWED','MATCHED','REJECTED') NOT NULL DEFAULT 'DISCOVERED',
  created_by CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  reviewed_by CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_kg_topic_scope (scope_hash,candidate_key),
  CHECK (state<>'MATCHED' OR (canonical_knowledge_id IS NOT NULL AND reviewed_by IS NOT NULL)),
  FOREIGN KEY (subject_id) REFERENCES `subjects`(id),
  FOREIGN KEY (canonical_knowledge_id) REFERENCES `knowledge_points`(id),
  FOREIGN KEY (created_by) REFERENCES `users`(id),
  FOREIGN KEY (reviewed_by) REFERENCES `users`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kg_topic_reference_links` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  candidate_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  source_item_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  locator VARCHAR(255) NOT NULL,
  evidence_note VARCHAR(1000) NOT NULL,
  status ENUM('UNVERIFIED','VERIFIED','STALE') NOT NULL DEFAULT 'UNVERIFIED',
  verified_at DATETIME(6) NULL,
  UNIQUE KEY uq_kg_topic_ref (candidate_id,source_item_id,locator),
  FOREIGN KEY (candidate_id) REFERENCES `kg_topic_candidates`(id),
  FOREIGN KEY (source_item_id) REFERENCES `kg_source_items`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Candidate only. Apply after R2 + 03A in isolated MySQL. Cross-row invariants in Core service.

CREATE TABLE `parse_profiles` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  profile_key VARCHAR(80) NOT NULL,
  revision INT UNSIGNED NOT NULL,
  config_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  format_policy JSON NOT NULL,
  max_bytes BIGINT UNSIGNED NOT NULL,
  max_units INT UNSIGNED NOT NULL,
  max_pixels BIGINT UNSIGNED NOT NULL,
  max_seconds INT UNSIGNED NOT NULL,
  engine_manifest JSON NOT NULL,
  UNIQUE KEY uq_parse_profile (profile_key,revision),
  CHECK (max_bytes>0 AND max_units>0 AND max_pixels>0 AND max_seconds>0),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_preflights` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  actor_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  snapshot_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  document_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  document_version BIGINT UNSIGNED NULL,
  source_epoch BIGINT UNSIGNED NOT NULL,
  source_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  profile_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  immutable_object_ref VARCHAR(512) NOT NULL,
  media_type VARCHAR(120) NOT NULL,
  byte_size BIGINT UNSIGNED NOT NULL,
  planned_units INT UNSIGNED NULL,
  state ENUM('ELIGIBLE','BLOCKED') NOT NULL,
  error_code VARCHAR(80) NULL,
  expires_at DATETIME(6) NOT NULL,
  FOREIGN KEY (actor_id) REFERENCES `users`(id),
  FOREIGN KEY (snapshot_id) REFERENCES `kg_source_snapshots`(id),
  FOREIGN KEY (document_id) REFERENCES `documents`(id),
  FOREIGN KEY (profile_id) REFERENCES `parse_profiles`(id),
  CHECK ((snapshot_id IS NOT NULL AND document_id IS NULL AND document_version IS NULL) OR (snapshot_id IS NULL AND document_id IS NOT NULL AND document_version IS NOT NULL)),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_jobs` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  preflight_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  actor_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  request_key VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  request_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  state ENUM('QUEUED','RUNNING','CANCEL_REQUESTED','CANCELLED','FAILED','REVIEW','HANDED_OFF','BLOCKED') NOT NULL,
  planned_units INT UNSIGNED NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_parse_request (actor_id,request_key),
  UNIQUE KEY uq_parse_preflight (preflight_id),
  FOREIGN KEY (preflight_id) REFERENCES `parse_preflights`(id),
  FOREIGN KEY (actor_id) REFERENCES `users`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_units` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  job_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  unit_no INT UNSIGNED NOT NULL,
  unit_locator JSON NOT NULL,
  state ENUM('QUEUED','LEASED','DONE','FAILED','CANCELLED') NOT NULL,
  fence BIGINT UNSIGNED NOT NULL DEFAULT 0,
  attempt INT UNSIGNED NOT NULL DEFAULT 0,
  worker_id VARCHAR(128) NULL,
  lease_until DATETIME(6) NULL,
  not_before DATETIME(6) NOT NULL,
  result_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  result_object_ref VARCHAR(512) NULL,
  error_code VARCHAR(80) NULL,
  UNIQUE KEY uq_parse_unit (job_id,unit_no),
  KEY ix_parse_claim (state,not_before,lease_until),
  CHECK (state<>'DONE' OR (result_hash IS NOT NULL AND result_object_ref IS NOT NULL)),
  FOREIGN KEY (job_id) REFERENCES `parse_jobs`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_revisions` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  job_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  parent_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  revision INT UNSIGNED NOT NULL,
  manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  manifest_object_ref VARCHAR(512) NOT NULL,
  state ENUM('REVIEW','READY','BLOCKED','SUPERSEDED') NOT NULL,
  critical_issues INT UNSIGNED NOT NULL,
  unit_count INT UNSIGNED NOT NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_parse_revision (job_id,revision),
  FOREIGN KEY (job_id) REFERENCES `parse_jobs`(id),
  FOREIGN KEY (parent_revision_id) REFERENCES `parse_revisions`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_blocks` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  ordinal INT UNSIGNED NOT NULL,
  kind ENUM('text','heading','code','formula','table','image','figure') NOT NULL,
  locator JSON NOT NULL,
  payload JSON NOT NULL,
  block_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  review_state ENUM('UNREVIEWED','NEEDS_REVIEW','ACCEPTED','REJECTED') NOT NULL,
  UNIQUE KEY uq_parse_block (revision_id,ordinal),
  FOREIGN KEY (revision_id) REFERENCES `parse_revisions`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_review_edits` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  base_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  new_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  base_block_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  actor_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  reason VARCHAR(1000) NOT NULL,
  old_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  new_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  FOREIGN KEY (base_revision_id) REFERENCES `parse_revisions`(id),
  FOREIGN KEY (new_revision_id) REFERENCES `parse_revisions`(id),
  FOREIGN KEY (base_block_id) REFERENCES `parse_blocks`(id),
  FOREIGN KEY (actor_id) REFERENCES `users`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_candidates` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  candidate_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  kind ENUM('CONCEPT','FORMULA','THEOREM','ALGORITHM','EXAMPLE','EXAM_POINT') NOT NULL,
  label VARCHAR(255) NOT NULL,
  state ENUM('PENDING','MATCHED','NEW_CANDIDATE','REJECTED') NOT NULL,
  public_topic_candidate_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_parse_candidate (revision_id,candidate_hash),
  FOREIGN KEY (revision_id) REFERENCES `parse_revisions`(id),
  FOREIGN KEY (public_topic_candidate_id) REFERENCES `kg_topic_candidates`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_candidate_evidence` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  candidate_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  block_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  begin_cp INT UNSIGNED NOT NULL,
  end_cp INT UNSIGNED NOT NULL,
  evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  CHECK (end_cp>begin_cp),
  UNIQUE KEY uq_parse_evidence (candidate_id,block_id,begin_cp,end_cp),
  FOREIGN KEY (candidate_id) REFERENCES `parse_candidates`(id),
  FOREIGN KEY (block_id) REFERENCES `parse_blocks`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `parse_handoff_heads` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  scope_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  source_epoch BIGINT UNSIGNED NOT NULL,
  approved_by CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  state ENUM('READY','BLOCKED') NOT NULL,
  UNIQUE KEY uq_parse_head (scope_hash),
  FOREIGN KEY (revision_id) REFERENCES `parse_revisions`(id),
  FOREIGN KEY (approved_by) REFERENCES `users`(id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
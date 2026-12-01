-- Candidate only. No production migration executed. Cross-row invariants and authority in INTEGRATION.md.

CREATE TABLE `sw_chunk_profiles` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  profile_key VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  revision INT UNSIGNED NOT NULL,
  profile_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  config JSON NOT NULL,
  tokenizer_ref VARCHAR(255) NOT NULL,
  hard_token_limit INT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_sw_cp_rev (profile_key,revision),
  UNIQUE KEY uq_sw_cp_hash (profile_hash),
  CHECK (hard_token_limit>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_chunk_sets` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  handoff_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  handoff_version BIGINT UNSIGNED NOT NULL,
  parse_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  source_epoch BIGINT UNSIGNED NOT NULL,
  profile_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  owner_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  namespace_kind ENUM('PUBLIC_SUBJECT','PRIVATE_OWNER','SANDBOX') NOT NULL,
  scope_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  input_manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  output_manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  output_object_ref VARCHAR(512) NULL,
  state ENUM('DRAFT','BUILDING','REVIEW','READY','BLOCKED','FAILED','SUPERSEDED') NOT NULL,
  chunk_count INT UNSIGNED NULL,
  issue_count INT UNSIGNED NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (handoff_id) REFERENCES `parse_handoff_heads`(id),
  FOREIGN KEY (parse_revision_id) REFERENCES `parse_revisions`(id),
  FOREIGN KEY (profile_id) REFERENCES `sw_chunk_profiles`(id),
  FOREIGN KEY (owner_id) REFERENCES `users`(id),
  UNIQUE KEY uq_sw_cs_identity (handoff_id,handoff_version,profile_id,namespace_kind),
  CHECK ((namespace_kind='PRIVATE_OWNER' AND owner_id IS NOT NULL) OR (namespace_kind<>'PRIVATE_OWNER' AND owner_id IS NULL)),
  CHECK (state<>'READY' OR (output_manifest_hash IS NOT NULL AND output_object_ref IS NOT NULL AND chunk_count IS NOT NULL AND issue_count IS NOT NULL AND issue_count=0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_embedding_profiles` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  profile_key VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  revision INT UNSIGNED NOT NULL,
  fingerprint CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  model_ref VARCHAR(255) NOT NULL,
  model_revision VARCHAR(255) NOT NULL,
  tokenizer_ref VARCHAR(255) NOT NULL,
  query_template TEXT NOT NULL,
  document_template TEXT NOT NULL,
  dimension INT UNSIGNED NOT NULL,
  metric ENUM('COSINE','DOT','L2') NOT NULL,
  normalized BOOLEAN NOT NULL,
  dtype ENUM('F32','F16') NOT NULL,
  max_tokens INT UNSIGNED NOT NULL,
  config JSON NOT NULL,
  state ENUM('DRAFT','VERIFIED','BLOCKED') NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_sw_ep_rev (profile_key,revision),
  UNIQUE KEY uq_sw_ep_fp (fingerprint),
  CHECK (dimension>0 AND max_tokens>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_index_namespaces` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  namespace_key CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  kind ENUM('PUBLIC_SUBJECT','PRIVATE_OWNER','SANDBOX') NOT NULL,
  owner_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  scope_key VARCHAR(160) NOT NULL,
  epoch BIGINT UNSIGNED NOT NULL DEFAULT 1,
  state ENUM('ACTIVE','BLOCKED') NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_sw_ns_key (namespace_key),
  FOREIGN KEY (owner_id) REFERENCES `users`(id),
  CHECK ((kind='PRIVATE_OWNER' AND owner_id IS NOT NULL) OR (kind<>'PRIVATE_OWNER' AND owner_id IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_index_builds` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  namespace_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  namespace_epoch BIGINT UNSIGNED NOT NULL,
  profile_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  generation_key VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  input_set_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  point_set_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  expected_points BIGINT UNSIGNED NOT NULL,
  actual_points BIGINT UNSIGNED NULL,
  state ENUM('QUEUED','RUNNING','VERIFYING','VERIFIED','ACTIVE','RETIRED','FAILED','BLOCKED','CANCELLED') NOT NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (namespace_id) REFERENCES `sw_index_namespaces`(id),
  FOREIGN KEY (profile_id) REFERENCES `sw_embedding_profiles`(id),
  UNIQUE KEY uq_sw_generation (generation_key),
  CHECK (state NOT IN ('VERIFIED','ACTIVE','RETIRED') OR (actual_points=expected_points AND actual_points IS NOT NULL AND point_set_hash IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_index_build_sets` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  build_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  chunk_set_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  set_manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  source_epoch BIGINT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (build_id) REFERENCES `sw_index_builds`(id),
  FOREIGN KEY (chunk_set_id) REFERENCES `sw_chunk_sets`(id),
  UNIQUE KEY uq_sw_build_set (build_id,chunk_set_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_index_heads` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  namespace_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  build_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  namespace_epoch BIGINT UNSIGNED NOT NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  state ENUM('EMPTY','ACTIVE','BLOCKED') NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (namespace_id) REFERENCES `sw_index_namespaces`(id),
  FOREIGN KEY (build_id) REFERENCES `sw_index_builds`(id),
  UNIQUE KEY uq_sw_head (namespace_id),
  CHECK (state<>'ACTIVE' OR build_id IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_index_jobs` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  chunk_set_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  build_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  kind ENUM('CHUNK','EMBED','VERIFY') NOT NULL,
  job_key CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  input_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  result_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  state ENUM('QUEUED','LEASED','DONE','FAILED','UNKNOWN','CANCELLED','BLOCKED') NOT NULL,
  fence BIGINT UNSIGNED NOT NULL DEFAULT 0,
  lease_until DATETIME(6) NULL,
  worker_id VARCHAR(128) NULL,
  not_before DATETIME(6) NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (chunk_set_id) REFERENCES `sw_chunk_sets`(id),
  FOREIGN KEY (build_id) REFERENCES `sw_index_builds`(id),
  UNIQUE KEY uq_sw_job_key (job_key),
  KEY ix_sw_job_claim (state,not_before,lease_until),
  CHECK ((kind='CHUNK' AND chunk_set_id IS NOT NULL AND build_id IS NULL) OR (kind<>'CHUNK' AND chunk_set_id IS NULL AND build_id IS NOT NULL)),
  CHECK (state<>'DONE' OR result_hash IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_index_validation_reports` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  build_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  report_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  input_manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  report_object_ref VARCHAR(512) NOT NULL,
  verdict ENUM('PASS','FAIL','UNKNOWN') NOT NULL,
  sandbox_only BOOLEAN NOT NULL,
  reviewer_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (build_id) REFERENCES `sw_index_builds`(id),
  FOREIGN KEY (reviewer_id) REFERENCES `users`(id),
  UNIQUE KEY uq_sw_val (build_id,report_hash)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_index_cleanup_tasks` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  namespace_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  build_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  event_key VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  target_epoch BIGINT UNSIGNED NOT NULL,
  store_kind ENUM('VECTOR','TEXT','CACHE','OBJECT','BACKUP') NOT NULL,
  target_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  state ENUM('PENDING','ACKED','FAILED','RETENTION_PENDING') NOT NULL,
  receipt_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (namespace_id) REFERENCES `sw_index_namespaces`(id),
  FOREIGN KEY (build_id) REFERENCES `sw_index_builds`(id),
  UNIQUE KEY uq_sw_cleanup (event_key,store_kind,target_hash),
  CHECK (state<>'ACKED' OR receipt_hash IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

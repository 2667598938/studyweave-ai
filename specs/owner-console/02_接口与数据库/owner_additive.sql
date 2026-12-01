-- R3 Batch01 candidate additive DDL. Apply after R2 core_schema.sql in disposable MySQL 8 only.
-- No DROP/ALTER of inherited tables. No production migration.
SET time_zone = '+00:00';

CREATE TABLE `owner_role_grants` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `principal_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `role_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `scope` VARCHAR(128) NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `expires_at` DATETIME(6) NULL,
  `granted_by` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `version` BIGINT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  KEY ix_principal (principal_id,state,expires_at),
  FOREIGN KEY (principal_id) REFERENCES users(id),
  FOREIGN KEY (role_id) REFERENCES roles(id),
  FOREIGN KEY (granted_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_change_requests` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `requester_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `action` VARCHAR(100) NOT NULL,
  `target_type` VARCHAR(32) NOT NULL,
  `target_id` VARCHAR(128) NOT NULL,
  `target_version` BIGINT UNSIGNED NOT NULL,
  `payload` JSON NOT NULL,
  `payload_hash` CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `reason` VARCHAR(1000) NOT NULL,
  `risk` VARCHAR(32) NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `expires_at` DATETIME(6) NOT NULL,
  `idempotency_key` VARCHAR(128) NOT NULL,
  `version` BIGINT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_actor_key (requester_id,idempotency_key),
  KEY ix_state_expiry (state,expires_at),
  FOREIGN KEY (requester_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_change_reviews` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `change_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `reviewer_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `decision` VARCHAR(32) NOT NULL,
  `payload_hash` CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `reason` VARCHAR(1000) NOT NULL,
  `reviewed_at` DATETIME(6) NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_reviewer (change_id,reviewer_id),
  FOREIGN KEY (change_id) REFERENCES owner_change_requests(id),
  FOREIGN KEY (reviewer_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_support_cases` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `user_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `category` VARCHAR(32) NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `assignee_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  `version` BIGINT UNSIGNED NOT NULL,
  `subject` VARCHAR(200) NOT NULL,
  `due_at` DATETIME(6) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  KEY ix_queue (state,assignee_id,updated_at),
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (assignee_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_asset_registry` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `asset_key` VARCHAR(100) NOT NULL,
  `revision` INT UNSIGNED NOT NULL,
  `kind` VARCHAR(32) NOT NULL,
  `object_key` VARCHAR(512) NOT NULL,
  `sha256` CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `license_status` VARCHAR(32) NOT NULL,
  `source_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  `state` VARCHAR(32) NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_asset_rev (asset_key,revision),
  FOREIGN KEY (source_id) REFERENCES source_registry(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_provider_configs` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `provider_key` VARCHAR(100) NOT NULL,
  `credential_ref` VARCHAR(255) NOT NULL,
  `revision` INT UNSIGNED NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `health_state` VARCHAR(32) NOT NULL,
  `authorization_ref` VARCHAR(255) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_provider_rev (provider_key,revision)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_policy_versions` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `policy_key` VARCHAR(100) NOT NULL,
  `revision` INT UNSIGNED NOT NULL,
  `schema_key` VARCHAR(100) NOT NULL,
  `body` JSON NOT NULL,
  `body_hash` CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `effective_at` DATETIME(6) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_policy_rev (policy_key,revision)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_feature_flags` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `flag_key` VARCHAR(100) NOT NULL,
  `environment` VARCHAR(32) NOT NULL,
  `revision` INT UNSIGNED NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `rollout_basis_points` INT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_flag (flag_key,environment),
  CHECK (rollout_basis_points <= 10000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_work_items` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `work_key` VARCHAR(100) NOT NULL,
  `package_id` CHAR(3) NOT NULL,
  `level` CHAR(2) NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `commit_sha` VARCHAR(64) NULL,
  `version` BIGINT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_work (work_key),
  CHECK (level IN ('L0','L1','L2','L3','L4','L5'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_delivery_evidence` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `work_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `kind` VARCHAR(32) NOT NULL,
  `commit_sha` VARCHAR(64) NOT NULL,
  `artifact_uri` VARCHAR(512) NOT NULL,
  `artifact_sha256` CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `result` VARCHAR(32) NOT NULL,
  `verified_by` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_evidence (work_id,artifact_sha256),
  FOREIGN KEY (work_id) REFERENCES owner_work_items(id),
  FOREIGN KEY (verified_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_incidents` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `service` VARCHAR(100) NOT NULL,
  `dedup_key` VARCHAR(128) NOT NULL,
  `severity` VARCHAR(32) NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `assignee_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  `detected_at` DATETIME(6) NOT NULL,
  `resolved_at` DATETIME(6) NULL,
  `version` BIGINT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_incident (dedup_key),
  KEY ix_incident (state,severity,detected_at),
  FOREIGN KEY (assignee_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_privacy_requests` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `user_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `kind` VARCHAR(32) NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `due_at` DATETIME(6) NOT NULL,
  `scope_code` VARCHAR(100) NOT NULL,
  `version` BIGINT UNSIGNED NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  KEY ix_privacy (state,due_at),
  FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_growth_experiments` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `experiment_key` VARCHAR(100) NOT NULL,
  `revision` INT UNSIGNED NOT NULL,
  `state` VARCHAR(32) NOT NULL,
  `metric_key` VARCHAR(100) NOT NULL,
  `allocation_basis_points` INT UNSIGNED NOT NULL,
  `eligibility_policy` VARCHAR(100) NOT NULL,
  `start_at` DATETIME(6) NULL,
  `end_at` DATETIME(6) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_experiment (experiment_key,revision),
  CHECK (allocation_basis_points <= 10000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `owner_experiment_assignments` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  `experiment_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `user_id` CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `arm` VARCHAR(32) NOT NULL,
  `assigned_at` DATETIME(6) NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_assignment (experiment_id,user_id),
  FOREIGN KEY (experiment_id) REFERENCES owner_growth_experiments(id),
  FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;


-- Candidate MySQL 8 DDL. Apply only after R2 + R3 01 + 02A/B/C in disposable DB.
-- Existing tables/constraints are not modified here. Verify actual migration names and data.
CREATE TABLE route_policy_versions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 environment VARCHAR(16) NOT NULL, revision BIGINT UNSIGNED NOT NULL,
 state VARCHAR(16) NOT NULL, rules_json JSON NOT NULL, content_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 created_by CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_route_policy_rev(environment,revision), FOREIGN KEY(created_by) REFERENCES users(id),
 FOREIGN KEY(change_id) REFERENCES owner_change_requests(id), CHECK(state IN ('DRAFT','APPROVED','RETIRED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE route_limit_policy_versions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 environment VARCHAR(16) NOT NULL, revision BIGINT UNSIGNED NOT NULL,
 state VARCHAR(16) NOT NULL, rules_json JSON NOT NULL, content_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 created_by CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_limit_rev(environment,revision), FOREIGN KEY(created_by) REFERENCES users(id),
 FOREIGN KEY(change_id) REFERENCES owner_change_requests(id), CHECK(state IN ('DRAFT','APPROVED','RETIRED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
-- One row per environment: immutable approved policy pointer; lock before changes/claims.
CREATE TABLE route_policy_heads (
 environment VARCHAR(16) PRIMARY KEY, route_policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 limit_policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, version BIGINT UNSIGNED NOT NULL,
 updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 FOREIGN KEY(route_policy_id) REFERENCES route_policy_versions(id), FOREIGN KEY(limit_policy_id) REFERENCES route_limit_policy_versions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
-- run_id references AI runtime by service contract, NOT cross-DB FK.
CREATE TABLE run_dispatch_controls (
 run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 user_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, environment VARCHAR(16) NOT NULL,
 mode VARCHAR(16) NOT NULL, selected_model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 mode_version BIGINT UNSIGNED NOT NULL DEFAULT 1, cancel_epoch BIGINT UNSIGNED NOT NULL DEFAULT 0,
 teaching_epoch BIGINT UNSIGNED NOT NULL, acl_epoch BIGINT UNSIGNED NOT NULL,
 closed_for_new BOOLEAN NOT NULL DEFAULT FALSE, deadline_at DATETIME(6) NOT NULL,
 updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 KEY ix_dispatch_user(user_id,closed_for_new), FOREIGN KEY(user_id) REFERENCES users(id),
 FOREIGN KEY(selected_model_id) REFERENCES model_catalog(id), CHECK(mode IN ('AUTO','SELECTED','LOCAL_ONLY')),
 CHECK(mode <> 'SELECTED' OR selected_model_id IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE route_circuit_states (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, environment VARCHAR(16) NOT NULL,
 provider_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 -- scope_key is provider ID for provider scope or model ID for model scope, enforced by service.
 scope_kind VARCHAR(12) NOT NULL, scope_key CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state VARCHAR(16) NOT NULL, version BIGINT UNSIGNED NOT NULL, opened_at DATETIME(6) NULL,
 probe_after DATETIME(6) NULL, consecutive_pass INT UNSIGNED NOT NULL DEFAULT 0,
 probe_inflight BOOLEAN NOT NULL DEFAULT FALSE, reason_code VARCHAR(64) NULL,
 UNIQUE KEY uq_circuit_scope(environment,scope_kind,scope_key), FOREIGN KEY(provider_id) REFERENCES provider_registry(id),
 FOREIGN KEY(model_id) REFERENCES model_catalog(id), CHECK(scope_kind IN ('PROVIDER','MODEL')),
 CHECK((scope_kind='PROVIDER' AND model_id IS NULL AND scope_key=provider_id) OR (scope_kind='MODEL' AND model_id IS NOT NULL AND scope_key=model_id)),
 CHECK(state IN ('CLOSED','OPEN','HALF_OPEN'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE route_circuit_observations (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, circuit_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 observation_key VARCHAR(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 circuit_version BIGINT UNSIGNED NOT NULL, outcome VARCHAR(20) NOT NULL, source_kind VARCHAR(16) NOT NULL,
 observed_at DATETIME(6) NOT NULL, evidence_ref VARCHAR(255) NOT NULL,
 UNIQUE KEY uq_circuit_observation(circuit_id,observation_key), KEY ix_circuit_window(circuit_id,observed_at),
 FOREIGN KEY(circuit_id) REFERENCES route_circuit_states(id), CHECK(outcome IN ('SUCCESS','UPSTREAM_FAILURE','UNKNOWN','EXCLUDED')),
 CHECK(source_kind IN ('USER_CALL','PLATFORM_PROBE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
-- Cross-service prepared_payload/job identifiers are verified by service contract.
CREATE TABLE dispatch_permit_route_bindings (
 permit_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, payload_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 payload_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 job_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, worker_fence BIGINT UNSIGNED NOT NULL,
 mode_version BIGINT UNSIGNED NOT NULL, cancel_epoch BIGINT UNSIGNED NOT NULL,
 teaching_epoch BIGINT UNSIGNED NOT NULL, acl_epoch BIGINT UNSIGNED NOT NULL,
 route_policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, limit_policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 FOREIGN KEY(permit_id) REFERENCES model_dispatch_permits(id), FOREIGN KEY(run_id) REFERENCES run_dispatch_controls(run_id),
 FOREIGN KEY(route_policy_id) REFERENCES route_policy_versions(id), FOREIGN KEY(limit_policy_id) REFERENCES route_limit_policy_versions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

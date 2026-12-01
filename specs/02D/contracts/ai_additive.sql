-- Candidate MySQL 8 DDL for AI database only, after R2 AI + 02A AI.
CREATE TABLE route_decision_details (
 decision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, mode_version BIGINT UNSIGNED NOT NULL,
 candidate_model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL, reason_codes JSON NOT NULL,
 candidate_scores JSON NOT NULL, slot_refs JSON NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY(decision_id) REFERENCES route_decisions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE prepared_payloads (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, adapter_version VARCHAR(64) NOT NULL,
 tokenizer_version VARCHAR(64) NOT NULL, payload_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 encrypted_object_ref VARCHAR(255) NOT NULL, context_window INT UNSIGNED NOT NULL, input_upper INT UNSIGNED NOT NULL,
 output_upper INT UNSIGNED NOT NULL, protocol_overhead_upper INT UNSIGNED NOT NULL,
 max_qty_json JSON NOT NULL, acl_epoch BIGINT UNSIGNED NOT NULL, teaching_epoch BIGINT UNSIGNED NOT NULL,
 state VARCHAR(16) NOT NULL, expires_at DATETIME(6) NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 KEY ix_payload_run(run_id,created_at), KEY ix_payload_expiry(state,expires_at), FOREIGN KEY(run_id) REFERENCES agent_runs(id),
 CHECK(state IN ('READY','INVALIDATED','EXPIRED')), CHECK(input_upper+output_upper+protocol_overhead_upper<=context_window)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE prepared_payload_items (
 payload_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, ordinal INT UNSIGNED NOT NULL,
 source_kind VARCHAR(24) NOT NULL, resource_ref VARCHAR(160) NOT NULL, resource_version VARCHAR(64) NOT NULL,
 content_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, token_upper INT UNSIGNED NOT NULL,
 required_item BOOLEAN NOT NULL, PRIMARY KEY(payload_id,ordinal), FOREIGN KEY(payload_id) REFERENCES prepared_payloads(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE scheduler_scope_gates (
 scope_key VARCHAR(100) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 waiting_count INT UNSIGNED NOT NULL, waiting_cap INT UNSIGNED NOT NULL, active_count INT UNSIGNED NOT NULL,
 active_cap INT UNSIGNED NOT NULL, version BIGINT UNSIGNED NOT NULL,
 CHECK(waiting_count<=waiting_cap), CHECK(active_count<=active_cap)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE dispatch_jobs (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 step_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL, step_key VARCHAR(100) NOT NULL, attempt INT UNSIGNED NOT NULL,
 parent_job_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL, scope_key VARCHAR(100) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 request_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE, payload_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 quote_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, permit_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 state VARCHAR(20) NOT NULL, fence BIGINT UNSIGNED NOT NULL DEFAULT 0, worker_id VARCHAR(100) NULL,
 lease_until DATETIME(6) NULL, ready_at DATETIME(6) NOT NULL, deadline_at DATETIME(6) NOT NULL,
 token_cost INT UNSIGNED NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_job_step(run_id,step_key,attempt), KEY ix_job_ready(scope_key,state,ready_at,deadline_at),
 FOREIGN KEY(run_id) REFERENCES agent_runs(id), FOREIGN KEY(step_id) REFERENCES agent_steps(id), FOREIGN KEY(parent_job_id) REFERENCES dispatch_jobs(id),
 FOREIGN KEY(scope_key) REFERENCES scheduler_scope_gates(scope_key), FOREIGN KEY(payload_id) REFERENCES prepared_payloads(id),
 CHECK(state IN ('WAITING','LEASED','PREPARING','CLAIMED','DONE','UNKNOWN','CANCELLED','EXPIRED','FAILED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE dispatch_capacity_leases (
 job_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, scope_key VARCHAR(100) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 fence BIGINT UNSIGNED NOT NULL, state VARCHAR(16) NOT NULL, acquired_at DATETIME(6) NOT NULL, expires_at DATETIME(6) NOT NULL,
 release_evidence_ref VARCHAR(255) NULL, FOREIGN KEY(job_id) REFERENCES dispatch_jobs(id),
 FOREIGN KEY(scope_key) REFERENCES scheduler_scope_gates(scope_key), KEY ix_lease_state(scope_key,state,expires_at),
 CHECK(state IN ('HELD','ISOLATED','RELEASED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE route_cache_entries (
 cache_key CHAR(64) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 kind VARCHAR(24) NOT NULL, content_ref VARCHAR(160) NOT NULL, content_version VARCHAR(64) NOT NULL,
 algo_version VARCHAR(64) NOT NULL, verification_ref VARCHAR(160) NOT NULL,
 state VARCHAR(16) NOT NULL, expires_at DATETIME(6) NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 KEY ix_cache_content(content_ref,content_version), KEY ix_cache_expiry(state,expires_at),
 CHECK(kind IN ('PUBLIC_REVIEWED','DETERMINISTIC')), CHECK(state IN ('READY','INVALIDATED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE route_cache_invalidations (
 event_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, content_ref VARCHAR(160) NOT NULL,
 content_version VARCHAR(64) NOT NULL, state VARCHAR(16) NOT NULL, requested_at DATETIME(6) NOT NULL, completed_at DATETIME(6) NULL,
 KEY ix_cache_invalidation(state,requested_at), CHECK(state IN ('PENDING','DONE','FAILED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

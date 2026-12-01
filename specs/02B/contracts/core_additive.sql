-- Disposable MySQL 8 only. After R2, Batch01, 02A. Do not apply to production.
-- Inspect actual constraint name before applying; generated 02A CHECK normally provider_registry_chk_1.
-- The DROP/ADD is deliberately NOT executed here: require SHOW CREATE TABLE and verified migration.
-- ALTER TABLE provider_registry DROP CHECK provider_registry_chk_1, ADD CONSTRAINT ck_provider_release_state CHECK (state IN ('DRAFT','ENABLED','SUSPENDED'));
ALTER TABLE provider_registry ADD COLUMN release_epoch BIGINT UNSIGNED NOT NULL DEFAULT 1;
CREATE TABLE model_release_controls (
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 provider_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state VARCHAR(24) NOT NULL DEFAULT 'DRAFT', release_version BIGINT UNSIGNED NOT NULL DEFAULT 1,
 epoch BIGINT UNSIGNED NOT NULL DEFAULT 1, provider_epoch BIGINT UNSIGNED NOT NULL,
 active_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 FOREIGN KEY (provider_id,model_id) REFERENCES provider_model_bindings(provider_id,model_id),
 KEY ix_provider_state(provider_id,state),
 CHECK (state IN ('DRAFT','CANARY','ACTIVE','DRAINING','DISABLED','BLOCKED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE model_release_revisions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 release_version BIGINT UNSIGNED NOT NULL, provider_epoch BIGINT UNSIGNED NOT NULL,
 model_epoch BIGINT UNSIGNED NOT NULL, state VARCHAR(24) NOT NULL,
 change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL UNIQUE,
 execution_key VARCHAR(160) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
 actor_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 price_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 canary_bps INT UNSIGNED NOT NULL DEFAULT 0, audience_policy JSON NOT NULL,
 bucket_version INT UNSIGNED NOT NULL DEFAULT 1, salt_ref VARCHAR(128) NOT NULL,
 evidence_refs JSON NOT NULL, evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 reason VARCHAR(1000) NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_model_release_version(model_id,release_version), UNIQUE KEY uq_release_model_id(model_id,id),
 FOREIGN KEY (model_id) REFERENCES model_release_controls(model_id),
 FOREIGN KEY (change_id) REFERENCES owner_change_requests(id),
 FOREIGN KEY (actor_id) REFERENCES users(id), FOREIGN KEY (price_version_id) REFERENCES model_price_versions(id),
 CHECK (canary_bps<=10000), CHECK (state IN ('DRAFT','CANARY','ACTIVE','DRAINING','DISABLED','BLOCKED')),
 CHECK (state NOT IN ('CANARY','ACTIVE') OR price_version_id IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
ALTER TABLE model_release_controls ADD CONSTRAINT fk_active_release_revision FOREIGN KEY (model_id,active_revision_id) REFERENCES model_release_revisions(model_id,id);
CREATE TABLE model_dispatch_permits (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 request_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
 user_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 provider_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 credential_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 authorization_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 reservation_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
 price_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_version BIGINT UNSIGNED NOT NULL, release_version BIGINT UNSIGNED NOT NULL,
 model_epoch BIGINT UNSIGNED NOT NULL, provider_epoch BIGINT UNSIGNED NOT NULL,
 provider_version BIGINT UNSIGNED NOT NULL, credential_version BIGINT UNSIGNED NOT NULL,
 payload_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 required_capability VARCHAR(24) NOT NULL, authorization_context_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 worker_audience VARCHAR(100) NOT NULL, claimed_worker VARCHAR(100) NULL,
 claim_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL UNIQUE,
 state VARCHAR(24) NOT NULL DEFAULT 'ISSUED', expires_at DATETIME(6) NOT NULL,
 claimed_at DATETIME(6) NULL, receipt_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 FOREIGN KEY (user_id) REFERENCES users(id), FOREIGN KEY (model_id) REFERENCES model_release_controls(model_id),
 FOREIGN KEY (provider_id,model_id) REFERENCES provider_model_bindings(provider_id,model_id),
 FOREIGN KEY (provider_id,credential_id) REFERENCES provider_credentials(provider_id,id),
 FOREIGN KEY (provider_id,authorization_id) REFERENCES provider_authorizations(provider_id,id),
 FOREIGN KEY (reservation_id) REFERENCES quota_reservations(id), FOREIGN KEY (price_version_id) REFERENCES model_price_versions(id),
 KEY ix_model_state(model_id,state,updated_at), KEY ix_expiry(state,expires_at),
 CHECK (state IN ('ISSUED','CLAIMED','REVOKED','EXPIRED','UNKNOWN','FINAL')),
 CHECK (state NOT IN ('CLAIMED','UNKNOWN','FINAL') OR (claim_id IS NOT NULL AND claimed_at IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
-- Cross-row invariants (request/user/price match reservation, revision/epoch match, version monotonic) enforced in locked domain transaction; DB checks alone insufficient.

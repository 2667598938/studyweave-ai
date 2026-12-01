-- MySQL 8 candidate DDL. Apply only to disposable DB after validated R2/01/02A-D migrations.
-- Cross-row invariants, state transitions and immutability require domain transactions.
CREATE TABLE eval_bundle_versions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 revision BIGINT UNSIGNED NOT NULL,
 manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 manifest_ref VARCHAR(512) NOT NULL,
 upstream_revision VARCHAR(160) NOT NULL,
 state VARCHAR(16) NOT NULL,
 change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (model_id) REFERENCES model_catalog(id),
 FOREIGN KEY (change_id) REFERENCES owner_change_requests(id),
 UNIQUE KEY uq_bundle_revision(model_id,revision),
 UNIQUE KEY uq_bundle_hash(model_id,manifest_hash),
 CHECK (state IN ('DRAFT','APPROVED','RETIRED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE quality_policy_versions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 scope_key VARCHAR(128) NOT NULL,
 revision BIGINT UNSIGNED NOT NULL,
 phase VARCHAR(12) NOT NULL,
 policy_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 thresholds JSON NOT NULL,
 change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (change_id) REFERENCES owner_change_requests(id),
 UNIQUE KEY uq_quality_policy(scope_key,phase,revision),
 CHECK (phase IN ('CANARY','ACTIVE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE quality_qualifications (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 bundle_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 scope_key VARCHAR(128) NOT NULL,
 phase VARCHAR(12) NOT NULL,
 report_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 report_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 dataset_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 canary_report_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
 state VARCHAR(16) NOT NULL,
 change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 valid_until DATETIME(6) NOT NULL,
 approved_at DATETIME(6) NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (model_id) REFERENCES model_catalog(id),
 FOREIGN KEY (bundle_id) REFERENCES eval_bundle_versions(id),
 FOREIGN KEY (policy_id) REFERENCES quality_policy_versions(id),
 FOREIGN KEY (change_id) REFERENCES owner_change_requests(id),
 KEY ix_qualification(model_id,scope_key,phase,state,valid_until),
 UNIQUE KEY uq_qual_change(change_id),
 CHECK (state IN ('REQUESTED','APPROVED','REJECTED','REVOKED')),
 CHECK (phase IN ('CANARY','ACTIVE')),
 CHECK (phase <> 'ACTIVE' OR canary_report_hash IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE release_quality_bindings (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 release_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 qualification_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 scope_key VARCHAR(128) NOT NULL,
 bundle_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (release_revision_id) REFERENCES model_release_revisions(id),
 FOREIGN KEY (qualification_id) REFERENCES quality_qualifications(id),
 UNIQUE KEY uq_release_scope(release_revision_id,scope_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE quality_revocation_events (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 qualification_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 actor_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 operation_key VARCHAR(128) NOT NULL,
 reason VARCHAR(500) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (qualification_id) REFERENCES quality_qualifications(id),
 FOREIGN KEY (actor_id) REFERENCES users(id),
 UNIQUE KEY uq_revocation_operation(operation_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE quality_incident_links (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 incident_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 qualification_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 report_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (incident_id) REFERENCES quality_incidents(id),
 FOREIGN KEY (qualification_id) REFERENCES quality_qualifications(id),
 UNIQUE KEY uq_incident_qualification(incident_id,qualification_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE model_evidence_cards (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 qualification_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 revision BIGINT UNSIGNED NOT NULL,
 summary JSON NOT NULL,
 summary_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state VARCHAR(16) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (qualification_id) REFERENCES quality_qualifications(id),
 FOREIGN KEY (model_id) REFERENCES model_catalog(id),
 FOREIGN KEY (change_id) REFERENCES owner_change_requests(id),
 UNIQUE KEY uq_evidence_card(qualification_id,revision),
 CHECK (state IN ('DRAFT','PUBLISHED','WITHDRAWN'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

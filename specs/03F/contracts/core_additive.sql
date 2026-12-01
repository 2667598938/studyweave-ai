-- Candidate MySQL 8 additive DDL. Not executed. All IDs ASCII binary; timestamps UTC.
CREATE TABLE sw_teaching_policy_versions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 scope_key VARCHAR(100) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 revision BIGINT UNSIGNED NOT NULL,
 policy_json JSON NOT NULL, policy_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 qualification_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL COMMENT '02E quality qualification',
 sandbox_only BOOLEAN NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE(scope_key,revision), CHECK(sandbox_only OR qualification_ref IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_teaching_policy_heads (
 scope_key VARCHAR(100) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 version BIGINT UNSIGNED NOT NULL, epoch BIGINT UNSIGNED NOT NULL,
 state ENUM('ACTIVE','BLOCKED') NOT NULL,
 FOREIGN KEY(policy_id) REFERENCES sw_teaching_policy_versions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_teaching_deliveries (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 principal_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 request_key VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 request_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 policy_epoch BIGINT UNSIGNED NOT NULL, scope_key VARCHAR(100) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 task_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 obligations_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 snapshot_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 draft_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL COMMENT 'AI external id',
 draft_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
 receipt_manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
 artifact_ref VARCHAR(512) NULL COMMENT 'controlled object ref', artifact_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
 state ENUM('CREATED','VERIFYING','RELEASED','REJECTED','ABSTAINED','BLOCKED','CANCELLED','EXPIRED','WITHDRAWN') NOT NULL,
 reason_code VARCHAR(80) NULL, version BIGINT UNSIGNED NOT NULL,
 expires_at DATETIME(6) NOT NULL, released_at DATETIME(6) NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY(principal_id) REFERENCES users(id), FOREIGN KEY(policy_id) REFERENCES sw_teaching_policy_versions(id),
 UNIQUE(principal_id,request_key),
 CHECK(state<>'RELEASED' OR (draft_ref IS NOT NULL AND draft_hash IS NOT NULL AND receipt_manifest_hash IS NOT NULL AND artifact_ref IS NOT NULL AND artifact_hash IS NOT NULL AND released_at IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_teaching_incident_impacts (
 incident_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 delivery_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 affected_version BIGINT UNSIGNED NOT NULL,
 impact_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state ENUM('PENDING','BLOCKED','NOTIFIED','REVIEWED') NOT NULL,
 PRIMARY KEY(incident_id,delivery_id), FOREIGN KEY(incident_id) REFERENCES quality_incidents(id), FOREIGN KEY(delivery_id) REFERENCES sw_teaching_deliveries(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

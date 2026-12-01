-- AI database only, candidate after R2 AI. No cross-database FK.
-- Dedicated synthetic probe execution; existing model_calls has mandatory user-agent run_id and is not appropriate for this purpose.
CREATE TABLE platform_probe_calls (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 probe_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 credential_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 provider_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 capability VARCHAR(24) NOT NULL,
 fence BIGINT UNSIGNED NOT NULL,
 state VARCHAR(24) NOT NULL,
 provider_request_id VARCHAR(160) NULL,
 raw_usage JSON NULL,
 cost_minor DECIMAL(24,8) NULL,
 currency CHAR(3) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 price_snapshot_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_probe_cap (probe_id,capability),
 KEY ix_probe_unknown (state,updated_at),
 CHECK (state IN ('CREATED','DISPATCHING','SUCCEEDED','FAILED','UNKNOWN')),
 CHECK (cost_minor IS NULL OR cost_minor>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
-- Runtime credential binding for future production dispatch. No student traffic enabled in 02A.
CREATE TABLE model_call_config_bindings (
 call_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 provider_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 provider_version BIGINT UNSIGNED NOT NULL,
 credential_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 model_version BIGINT UNSIGNED NOT NULL,
 dispatch_permit_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
 FOREIGN KEY (call_id) REFERENCES model_calls(id),
 KEY ix_credential_call (credential_id,call_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

SET @gateway_overage_ddl = (
    SELECT IF(COUNT(*) = 0,
        'ALTER TABLE gateway_platform_budgets ADD COLUMN overage DECIMAL(24,8) NOT NULL DEFAULT 0 CHECK (overage >= 0)',
        'SELECT 1')
    FROM information_schema.columns
    WHERE table_schema=DATABASE() AND table_name='gateway_platform_budgets' AND column_name='overage'
);
PREPARE gateway_overage_stmt FROM @gateway_overage_ddl;
EXECUTE gateway_overage_stmt;
DEALLOCATE PREPARE gateway_overage_stmt;

CREATE TABLE IF NOT EXISTS gateway_send_tariffs (
    environment VARCHAR(16) NOT NULL,
    permit_ref VARCHAR(128) NOT NULL,
    rate_version VARCHAR(128) NOT NULL,
    provider_model VARCHAR(128) NOT NULL,
    normalizer_revision VARCHAR(128) NOT NULL,
    cache_read_mode VARCHAR(16) NOT NULL CHECK (cache_read_mode IN ('NOT_APPLICABLE','REQUIRED_COUNT')),
    max_counter BIGINT NOT NULL CHECK (max_counter BETWEEN 1 AND 1000000000),
    input_rate DECIMAL(24,8) NOT NULL CHECK (input_rate BETWEEN 0 AND 1000000),
    cache_rate DECIMAL(24,8) NULL CHECK (cache_rate BETWEEN 0 AND 1000000),
    output_rate DECIMAL(24,8) NOT NULL CHECK (output_rate BETWEEN 0 AND 1000000),
    claimed_sha256 CHAR(64) NULL,
    PRIMARY KEY (environment, permit_ref),
    FOREIGN KEY (environment, permit_ref) REFERENCES gateway_send_permits (environment, permit_ref),
    CHECK ((cache_read_mode='REQUIRED_COUNT' AND cache_rate IS NOT NULL)
        OR (cache_read_mode='NOT_APPLICABLE' AND cache_rate IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS gateway_usage_receipts (
    environment VARCHAR(16) NOT NULL,
    permit_ref VARCHAR(128) NOT NULL,
    attempt_id VARCHAR(128) NOT NULL,
    evidence_sha256 CHAR(64) NOT NULL,
    state VARCHAR(24) NOT NULL CHECK (state IN ('AWAIT_RECONCILIATION','SETTLED','COST_OVERAGE')),
    provider_request_ref VARCHAR(128) NULL,
    provider_response_ref VARCHAR(128) NULL,
    finish_reason VARCHAR(32) NULL,
    evidence_issue VARCHAR(64) NULL,
    normalizer_revision VARCHAR(128) NOT NULL,
    input_tokens BIGINT NULL CHECK (input_tokens >= 0),
    cache_tokens BIGINT NULL CHECK (cache_tokens >= 0),
    output_tokens BIGINT NULL CHECK (output_tokens >= 0),
    reasoning_tokens BIGINT NULL CHECK (reasoning_tokens >= 0),
    rate_version VARCHAR(128) NULL,
    currency CHAR(3) NOT NULL,
    actual_cost DECIMAL(24,8) NULL CHECK (actual_cost >= 0),
    overage DECIMAL(24,8) NULL CHECK (overage >= 0),
    recorded_at DATETIME(6) NOT NULL,
    PRIMARY KEY (environment, permit_ref),
    UNIQUE KEY uq_gateway_usage_attempt (environment, attempt_id),
    FOREIGN KEY (environment, permit_ref) REFERENCES gateway_send_permits (environment, permit_ref),
    CHECK ((state='AWAIT_RECONCILIATION' AND actual_cost IS NULL AND overage IS NULL)
        OR (state IN ('SETTLED','COST_OVERAGE') AND actual_cost IS NOT NULL AND overage IS NOT NULL
            AND rate_version IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS gateway_usage_conflicts (
    environment VARCHAR(16) NOT NULL,
    permit_ref VARCHAR(128) NOT NULL,
    evidence_sha256 CHAR(64) NOT NULL,
    observed_at DATETIME(6) NOT NULL,
    PRIMARY KEY (environment, permit_ref, evidence_sha256),
    FOREIGN KEY (environment, permit_ref) REFERENCES gateway_usage_receipts (environment, permit_ref)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

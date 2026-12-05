CREATE TABLE IF NOT EXISTS gateway_platform_budgets (
    environment VARCHAR(16) NOT NULL CHECK (environment = 'test'),
    budget_id VARCHAR(128) NOT NULL,
    currency CHAR(3) NOT NULL,
    starts_at DATETIME(6) NOT NULL,
    ends_at DATETIME(6) NULL,
    state VARCHAR(8) NOT NULL CHECK (state IN ('ACTIVE','FROZEN')),
    cap DECIMAL(24,8) NOT NULL CHECK (cap >= 0),
    held DECIMAL(24,8) NOT NULL DEFAULT 0 CHECK (held >= 0),
    settled DECIMAL(24,8) NOT NULL DEFAULT 0 CHECK (settled >= 0),
    PRIMARY KEY (environment, budget_id),
    CHECK (ends_at IS NULL OR ends_at > starts_at),
    CHECK (held + settled <= cap)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS gateway_send_permits (
    environment VARCHAR(16) NOT NULL CHECK (environment = 'test'),
    permit_ref VARCHAR(128) NOT NULL,
    execution_id VARCHAR(128) NOT NULL,
    actor_id VARCHAR(128) NOT NULL,
    dispatch_sha256 CHAR(64) NOT NULL,
    canonical_payload_sha256 CHAR(64) NOT NULL,
    wire_payload_sha256 CHAR(64) NOT NULL,
    currency CHAR(3) NOT NULL,
    max_cost DECIMAL(24,8) NOT NULL CHECK (max_cost >= 0),
    max_yc BIGINT NOT NULL CHECK (max_yc >= 0),
    expires_at DATETIME(6) NOT NULL,
    state VARCHAR(16) NOT NULL CHECK (state IN ('AUTHORIZED','REVOKED','SEND_STARTED')),
    attempt_id VARCHAR(128) NULL,
    send_started_at DATETIME(6) NULL,
    PRIMARY KEY (environment, permit_ref),
    UNIQUE KEY uq_gateway_execution (environment, execution_id),
    UNIQUE KEY uq_gateway_attempt (environment, attempt_id),
    CHECK ((state = 'SEND_STARTED' AND attempt_id IS NOT NULL AND send_started_at IS NOT NULL)
        OR (state <> 'SEND_STARTED' AND attempt_id IS NULL AND send_started_at IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS gateway_permit_budgets (
    environment VARCHAR(16) NOT NULL,
    permit_ref VARCHAR(128) NOT NULL,
    budget_id VARCHAR(128) NOT NULL,
    PRIMARY KEY (environment, permit_ref, budget_id),
    FOREIGN KEY (environment, permit_ref) REFERENCES gateway_send_permits (environment, permit_ref),
    FOREIGN KEY (environment, budget_id) REFERENCES gateway_platform_budgets (environment, budget_id)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

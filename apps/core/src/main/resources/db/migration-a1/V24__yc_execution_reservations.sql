CREATE TABLE IF NOT EXISTS yc_wallets (
    environment VARCHAR(16) NOT NULL CHECK (environment='test'),
    account_id VARCHAR(128) NOT NULL,
    state VARCHAR(8) NOT NULL CHECK (state IN ('ACTIVE','FROZEN')),
    PRIMARY KEY (environment, account_id)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_grants (
    environment VARCHAR(16) NOT NULL,
    account_id VARCHAR(128) NOT NULL,
    grant_id VARCHAR(128) NOT NULL,
    obligation_ref VARCHAR(128) NOT NULL,
    source_ref VARCHAR(128) NOT NULL,
    source_kind VARCHAR(24) NOT NULL CHECK (source_kind IN
        ('MEMBERSHIP_MONTHLY','TOKEN_PACK_PURCHASE','MEMBERSHIP_INCREMENT','PROMOTION','COMPENSATION','PARTIAL_TRIAL')),
    issued_yc BIGINT NOT NULL CHECK (issued_yc > 0),
    scope_key VARCHAR(32) NOT NULL,
    price_path_ref VARCHAR(128) NOT NULL,
    PRIMARY KEY (environment, account_id, grant_id),
    UNIQUE KEY uq_yc_grant_obligation (environment, account_id, obligation_ref),
    FOREIGN KEY (environment, account_id) REFERENCES yc_wallets (environment, account_id)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_lots (
    environment VARCHAR(16) NOT NULL,
    account_id VARCHAR(128) NOT NULL,
    lot_id VARCHAR(128) NOT NULL,
    grant_id VARCHAR(128) NOT NULL,
    effective_from DATETIME(6) NOT NULL,
    expires_at DATETIME(6) NULL,
    state VARCHAR(8) NOT NULL CHECK (state IN ('ACTIVE','FROZEN')),
    face_yc BIGINT NOT NULL CHECK (face_yc > 0),
    available_yc BIGINT NOT NULL CHECK (available_yc >= 0),
    execution_held_yc BIGINT NOT NULL DEFAULT 0 CHECK (execution_held_yc >= 0),
    refund_held_yc BIGINT NOT NULL DEFAULT 0 CHECK (refund_held_yc >= 0),
    consumed_yc BIGINT NOT NULL DEFAULT 0 CHECK (consumed_yc >= 0),
    expired_yc BIGINT NOT NULL DEFAULT 0 CHECK (expired_yc >= 0),
    recovered_yc BIGINT NOT NULL DEFAULT 0 CHECK (recovered_yc >= 0),
    PRIMARY KEY (environment, account_id, lot_id),
    FOREIGN KEY (environment, account_id, grant_id) REFERENCES yc_grants (environment, account_id, grant_id),
    CHECK (expires_at IS NULL OR expires_at > effective_from),
    CHECK (face_yc = available_yc + execution_held_yc + refund_held_yc + consumed_yc + expired_yc + recovered_yc)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_execution_terms (
    environment VARCHAR(16) NOT NULL,
    permit_ref VARCHAR(128) NOT NULL,
    account_id VARCHAR(128) NOT NULL,
    authorization_ref VARCHAR(128) NOT NULL,
    consumer_kind VARCHAR(24) NOT NULL CHECK (consumer_kind='STUDENT_LEARNING'),
    scope_key VARCHAR(32) NOT NULL CHECK (scope_key='LOCAL_MODEL'),
    price_path_ref VARCHAR(128) NOT NULL,
    starts_at DATETIME(6) NOT NULL,
    expires_at DATETIME(6) NOT NULL,
    state VARCHAR(12) NOT NULL CHECK (state IN ('AUTHORIZED','REVOKED')),
    PRIMARY KEY (environment, permit_ref),
    FOREIGN KEY (environment, permit_ref) REFERENCES gateway_send_permits (environment, permit_ref),
    FOREIGN KEY (environment, account_id) REFERENCES yc_wallets (environment, account_id),
    CHECK (expires_at > starts_at)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_execution_reservations (
    environment VARCHAR(16) NOT NULL,
    execution_id VARCHAR(128) NOT NULL,
    account_id VARCHAR(128) NOT NULL,
    permit_ref VARCHAR(128) NOT NULL,
    authorization_ref VARCHAR(128) NOT NULL,
    scope_key VARCHAR(32) NOT NULL,
    price_path_ref VARCHAR(128) NOT NULL,
    maximum_yc BIGINT NOT NULL CHECK (maximum_yc > 0),
    state VARCHAR(12) NOT NULL CHECK (state='HELD'),
    held_at DATETIME(6) NOT NULL,
    PRIMARY KEY (environment, execution_id),
    UNIQUE KEY uq_yc_reservation_permit (environment, permit_ref),
    UNIQUE KEY uq_yc_reservation_account (environment, execution_id, account_id),
    FOREIGN KEY (environment, permit_ref) REFERENCES yc_execution_terms (environment, permit_ref),
    FOREIGN KEY (environment, execution_id) REFERENCES gateway_send_permits (environment, execution_id),
    FOREIGN KEY (environment, account_id) REFERENCES yc_wallets (environment, account_id)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_execution_allocations (
    environment VARCHAR(16) NOT NULL,
    execution_id VARCHAR(128) NOT NULL,
    ordinal INT NOT NULL CHECK (ordinal > 0),
    account_id VARCHAR(128) NOT NULL,
    lot_id VARCHAR(128) NOT NULL,
    held_yc BIGINT NOT NULL CHECK (held_yc > 0),
    original_expiry DATETIME(6) NULL,
    PRIMARY KEY (environment, execution_id, ordinal),
    UNIQUE KEY uq_yc_reservation_lot (environment, execution_id, lot_id),
    FOREIGN KEY (environment, execution_id, account_id) REFERENCES yc_execution_reservations (environment, execution_id, account_id),
    FOREIGN KEY (environment, account_id, lot_id) REFERENCES yc_lots (environment, account_id, lot_id)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_execution_entries (
    environment VARCHAR(16) NOT NULL,
    execution_id VARCHAR(128) NOT NULL,
    ordinal INT NOT NULL,
    entry_kind VARCHAR(24) NOT NULL CHECK (entry_kind='EXECUTION_HOLD'),
    amount_yc BIGINT NOT NULL CHECK (amount_yc > 0),
    recorded_at DATETIME(6) NOT NULL,
    PRIMARY KEY (environment, execution_id, ordinal, entry_kind),
    FOREIGN KEY (environment, execution_id, ordinal) REFERENCES yc_execution_allocations (environment, execution_id, ordinal)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

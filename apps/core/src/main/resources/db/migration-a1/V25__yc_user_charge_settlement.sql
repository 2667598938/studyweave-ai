SET @yc_hold_check = (
    SELECT tc.constraint_name FROM information_schema.table_constraints tc
    JOIN information_schema.check_constraints cc
      ON cc.constraint_schema=tc.constraint_schema AND cc.constraint_name=tc.constraint_name
    WHERE tc.table_schema=DATABASE() AND tc.table_name='yc_execution_reservations'
      AND cc.check_clause LIKE '%state%' AND cc.check_clause NOT LIKE '%SETTLED%'
    LIMIT 1
);
SET @yc_hold_ddl = IF(@yc_hold_check IS NULL, 'SELECT 1', CONCAT(
    'ALTER TABLE yc_execution_reservations DROP CHECK `', @yc_hold_check,
    '`, ADD CONSTRAINT chk_yc_reservation_final_state CHECK (state IN (''HELD'',''SETTLED''))'));
PREPARE yc_hold_stmt FROM @yc_hold_ddl;
EXECUTE yc_hold_stmt;
DEALLOCATE PREPARE yc_hold_stmt;

SET @yc_entry_check = (
    SELECT tc.constraint_name FROM information_schema.table_constraints tc
    JOIN information_schema.check_constraints cc
      ON cc.constraint_schema=tc.constraint_schema AND cc.constraint_name=tc.constraint_name
    WHERE tc.table_schema=DATABASE() AND tc.table_name='yc_execution_entries'
      AND cc.check_clause LIKE '%entry_kind%' AND cc.check_clause NOT LIKE '%EXECUTION_DEBIT%'
    LIMIT 1
);
SET @yc_entry_ddl = IF(@yc_entry_check IS NULL, 'SELECT 1', CONCAT(
    'ALTER TABLE yc_execution_entries DROP CHECK `', @yc_entry_check,
    '`, ADD CONSTRAINT chk_yc_execution_entry_kind CHECK (entry_kind IN ',
    '(''EXECUTION_HOLD'',''EXECUTION_DEBIT'',''RELEASE_AVAILABLE'',''RELEASE_EXPIRED''))'));
PREPARE yc_entry_stmt FROM @yc_entry_ddl;
EXECUTE yc_entry_stmt;
DEALLOCATE PREPARE yc_entry_stmt;

CREATE TABLE IF NOT EXISTS yc_charge_quotes (
    environment VARCHAR(16) NOT NULL,
    permit_ref VARCHAR(128) NOT NULL,
    price_path_ref VARCHAR(128) NOT NULL,
    rate_version VARCHAR(128) NOT NULL,
    billing_rule VARCHAR(24) NOT NULL CHECK (billing_rule='UNADJUSTED_TEXT_R1'),
    input_micro_yc BIGINT NOT NULL CHECK (input_micro_yc BETWEEN 0 AND 1000000000000),
    cache_micro_yc BIGINT NOT NULL CHECK (cache_micro_yc BETWEEN 0 AND 1000000000000),
    output_micro_yc BIGINT NOT NULL CHECK (output_micro_yc BETWEEN 0 AND 1000000000000),
    claimed_sha256 CHAR(64) NULL,
    PRIMARY KEY (environment, permit_ref),
    FOREIGN KEY (environment, permit_ref) REFERENCES yc_execution_terms (environment, permit_ref)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_charge_decisions (
    environment VARCHAR(16) NOT NULL,
    execution_id VARCHAR(128) NOT NULL,
    decision_ref VARCHAR(128) NOT NULL,
    usage_sha256 CHAR(64) NOT NULL,
    quote_sha256 CHAR(64) NOT NULL,
    quality_ref VARCHAR(128) NOT NULL,
    quality_outcome VARCHAR(32) NOT NULL CHECK (quality_outcome IN ('VERIFIED_DELIVERY','PLATFORM_NO_USABLE_RESULT')),
    starts_at DATETIME(6) NOT NULL,
    expires_at DATETIME(6) NOT NULL,
    state VARCHAR(12) NOT NULL CHECK (state IN ('AUTHORIZED','REVOKED')),
    PRIMARY KEY (environment, execution_id, decision_ref),
    UNIQUE KEY uq_yc_charge_decision_ref (environment, decision_ref),
    FOREIGN KEY (environment, execution_id) REFERENCES yc_execution_reservations (environment, execution_id),
    CHECK (expires_at > starts_at)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_charge_receipts (
    environment VARCHAR(16) NOT NULL,
    execution_id VARCHAR(128) NOT NULL,
    decision_ref VARCHAR(128) NOT NULL,
    usage_sha256 CHAR(64) NOT NULL,
    quote_sha256 CHAR(64) NOT NULL,
    quality_outcome VARCHAR(32) NOT NULL CHECK (quality_outcome IN ('VERIFIED_DELIVERY','PLATFORM_NO_USABLE_RESULT')),
    base_yc BIGINT NOT NULL CHECK (base_yc >= 0),
    cap_waived_yc BIGINT NOT NULL CHECK (cap_waived_yc >= 0),
    quality_waived_yc BIGINT NOT NULL CHECK (quality_waived_yc >= 0),
    charged_yc BIGINT NOT NULL CHECK (charged_yc >= 0),
    returned_yc BIGINT NOT NULL CHECK (returned_yc >= 0),
    expired_yc BIGINT NOT NULL CHECK (expired_yc >= 0),
    finalized_at DATETIME(6) NOT NULL,
    PRIMARY KEY (environment, execution_id),
    FOREIGN KEY (environment, execution_id, decision_ref)
        REFERENCES yc_charge_decisions (environment, execution_id, decision_ref),
    CHECK (base_yc = cap_waived_yc + quality_waived_yc + charged_yc)
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

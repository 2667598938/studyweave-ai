-- Terms are the isolated handoff from the membership contract authority.
-- Only that authority may supply them. The fulfillment endpoint cannot create or edit them.
CREATE TABLE IF NOT EXISTS yc_membership_terms (
    environment VARCHAR(16) NOT NULL CHECK (environment='test'),
    contract_ref VARCHAR(96) NOT NULL,
    account_id VARCHAR(128) NOT NULL CHECK (CHAR_LENGTH(account_id)=26),
    basis_kind VARCHAR(24) NOT NULL CHECK (basis_kind IN ('VERIFIED_PAYMENT','QUALIFIED_GIFT')),
    basis_ref VARCHAR(128) NOT NULL,
    policy_version VARCHAR(128) NOT NULL,
    price_path_ref VARCHAR(128) NOT NULL,
    contract_months INT NOT NULL CHECK (contract_months IN (1,3,12)),
    monthly_yc BIGINT NOT NULL CHECK (monthly_yc>0),
    authorization_state VARCHAR(12) NOT NULL CHECK (authorization_state IN ('VERIFIED','SUSPENDED')),
    activated_at DATETIME(6) NULL,
    ends_at DATETIME(6) NULL,
    PRIMARY KEY (environment, contract_ref),
    UNIQUE KEY uq_yc_membership_source (environment, basis_kind, basis_ref),
    UNIQUE KEY uq_yc_membership_subject (environment, contract_ref, account_id),
    KEY ix_yc_membership_active (environment, account_id, ends_at),
    CHECK (contract_ref<>'' AND basis_ref<>'' AND policy_version<>'' AND price_path_ref<>''),
    CHECK ((activated_at IS NULL AND ends_at IS NULL)
        OR (activated_at IS NOT NULL AND ends_at IS NOT NULL AND ends_at>activated_at))
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

CREATE TABLE IF NOT EXISTS yc_membership_receipts (
    environment VARCHAR(16) NOT NULL,
    contract_ref VARCHAR(96) NOT NULL,
    period_index INT NOT NULL CHECK (period_index BETWEEN 0 AND 11),
    account_id VARCHAR(128) NOT NULL,
    outcome VARCHAR(24) NOT NULL CHECK (outcome IN ('ISSUED','RESOLUTION_REQUIRED')),
    obligation_ref VARCHAR(128) NOT NULL,
    grant_id VARCHAR(128) NULL,
    policy_version VARCHAR(128) NOT NULL,
    price_path_ref VARCHAR(128) NOT NULL,
    committed_yc BIGINT NOT NULL CHECK (committed_yc>0),
    period_start DATETIME(6) NOT NULL,
    period_end DATETIME(6) NOT NULL,
    recorded_at DATETIME(6) NOT NULL,
    PRIMARY KEY (environment, contract_ref, period_index),
    FOREIGN KEY (environment, contract_ref, account_id)
        REFERENCES yc_membership_terms (environment, contract_ref, account_id),
    FOREIGN KEY (environment, account_id, grant_id)
        REFERENCES yc_grants (environment, account_id, grant_id),
    CHECK (period_end>period_start),
    CHECK ((outcome='ISSUED' AND grant_id IS NOT NULL AND recorded_at>=period_start AND recorded_at<period_end)
        OR (outcome='RESOLUTION_REQUIRED' AND grant_id IS NULL AND recorded_at>=period_end))
) ENGINE=InnoDB DEFAULT CHARSET=ascii COLLATE=ascii_bin;

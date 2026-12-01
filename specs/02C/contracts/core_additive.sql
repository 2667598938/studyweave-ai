-- Candidate MySQL 8; after R2, Batch01, 02A, 02B. DO NOT execute in production.
-- Check actual schema, migrate old prices before enabling new paths. State/overlap/cross-row guards also require domain transactions.

CREATE TABLE cost_versions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, revision INT UNSIGNED NOT NULL,
 currency CHAR(3) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, normalizer_version VARCHAR(80) NOT NULL, adapter_version VARCHAR(80) NOT NULL,
 valid_from DATETIME(6) NOT NULL, valid_until DATETIME(6) NOT NULL, state VARCHAR(24) NOT NULL,
 evidence_ref VARCHAR(200) NOT NULL, evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL UNIQUE,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6), UNIQUE KEY uq_cost_rev(model_id,revision), UNIQUE KEY uq_cost_model_id(model_id,id),
 FOREIGN KEY(model_id) REFERENCES model_catalog(id), FOREIGN KEY(change_id) REFERENCES owner_change_requests(id),
 CHECK(valid_until>valid_from), CHECK(state IN ('DRAFT','APPROVED','RETIRED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE cost_rate_lines (
 cost_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, dimension VARCHAR(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 unit VARCHAR(16) NOT NULL, block_units BIGINT UNSIGNED NOT NULL, rate_minor_per_block DECIMAL(24,8) NOT NULL,
 PRIMARY KEY(cost_version_id,dimension), FOREIGN KEY(cost_version_id) REFERENCES cost_versions(id),
 CHECK(block_units BETWEEN 1 AND 1000000000000), CHECK(rate_minor_per_block>=0),
 CHECK(unit IN ('TOKEN','IMAGE','SECOND','REQUEST'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE tariff_bindings (
 price_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, cost_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state VARCHAR(24) NOT NULL, version BIGINT UNSIGNED NOT NULL DEFAULT 1, change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL UNIQUE,
 active_model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin GENERATED ALWAYS AS (CASE WHEN state='ACTIVE' THEN model_id ELSE NULL END) STORED,
 UNIQUE KEY uq_active_model_price(active_model_id), UNIQUE KEY uq_tariff_model(model_id,price_version_id),
 FOREIGN KEY(price_version_id) REFERENCES model_price_versions(id), FOREIGN KEY(model_id,cost_version_id) REFERENCES cost_versions(model_id,id),
 FOREIGN KEY(change_id) REFERENCES owner_change_requests(id),
 CHECK(state IN ('DRAFT','APPROVED','ACTIVE','RETIRED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE tariff_rate_lines (
 price_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, dimension VARCHAR(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 micro_yc_per_unit BIGINT UNSIGNED NOT NULL, PRIMARY KEY(price_version_id,dimension),
 FOREIGN KEY(price_version_id) REFERENCES tariff_bindings(price_version_id), CHECK(micro_yc_per_unit<=1000000000000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_wallet_locks (
 user_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, version BIGINT UNSIGNED NOT NULL DEFAULT 1,
 FOREIGN KEY(user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_quotes (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, user_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, task_key CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 price_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, payload_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, purpose VARCHAR(80) NOT NULL,
 max_qty_json JSON NOT NULL, max_yc BIGINT UNSIGNED NOT NULL, max_cost_minor DECIMAL(24,8) NOT NULL, currency CHAR(3) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 expires_at DATETIME(6) NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY(user_id) REFERENCES users(id), FOREIGN KEY(model_id,price_version_id) REFERENCES tariff_bindings(model_id,price_version_id),
 KEY ix_quote_user(user_id,created_at), CHECK(max_yc<=999999999999999), CHECK(max_cost_minor>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_consents (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, budget_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE, initial_quote_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
 scope VARCHAR(8) NOT NULL, step_limit INT UNSIGNED NOT NULL, steps_reserved INT UNSIGNED NOT NULL DEFAULT 0,
 purpose VARCHAR(80) NOT NULL, state VARCHAR(24) NOT NULL, expires_at DATETIME(6) NOT NULL, consent_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6), FOREIGN KEY(budget_id) REFERENCES task_budgets(id), FOREIGN KEY(initial_quote_id) REFERENCES billing_quotes(id),
 CHECK(scope IN ('ONCE','TASK')), CHECK(step_limit BETWEEN 1 AND 1000), CHECK(steps_reserved<=step_limit),
 CHECK(scope<>'ONCE' OR step_limit=1), CHECK(state IN ('OPEN','CLOSED_FOR_NEW'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_cost_budgets (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, provider_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, currency CHAR(3) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 window_start DATETIME(6) NOT NULL, window_end DATETIME(6) NOT NULL, cap_minor DECIMAL(24,8) NOT NULL,
 reserved_minor DECIMAL(24,8) NOT NULL DEFAULT 0, settled_minor DECIMAL(24,8) NOT NULL DEFAULT 0, overage_minor DECIMAL(24,8) NOT NULL DEFAULT 0,
 state VARCHAR(24) NOT NULL, version BIGINT UNSIGNED NOT NULL DEFAULT 1, change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
 UNIQUE KEY uq_cost_window(provider_id,currency,window_start), FOREIGN KEY(provider_id) REFERENCES provider_registry(id),
 FOREIGN KEY(change_id) REFERENCES owner_change_requests(id), CHECK(window_end>window_start),
 CHECK(cap_minor>0 AND reserved_minor>=0 AND settled_minor>=0 AND overage_minor>=0),
 CHECK(reserved_minor+settled_minor<=cap_minor), CHECK(state IN ('OPEN','FROZEN','CLOSED')), CHECK(overage_minor=0 OR state='FROZEN')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_reservation_context (
 reservation_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, quote_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE, consent_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 price_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, cost_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, release_version BIGINT UNSIGNED NOT NULL, payload_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 FOREIGN KEY(reservation_id) REFERENCES quota_reservations(id), FOREIGN KEY(quote_id) REFERENCES billing_quotes(id),
 FOREIGN KEY(consent_id) REFERENCES billing_consents(id), FOREIGN KEY(price_version_id) REFERENCES tariff_bindings(price_version_id),
 FOREIGN KEY(cost_version_id) REFERENCES cost_versions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_cost_holds (
 reservation_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, budget_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, cost_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 max_minor DECIMAL(24,8) NOT NULL, actual_minor DECIMAL(24,8) NULL, state VARCHAR(24) NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY(reservation_id) REFERENCES quota_reservations(id), FOREIGN KEY(budget_id) REFERENCES billing_cost_budgets(id),
 FOREIGN KEY(cost_version_id) REFERENCES cost_versions(id), KEY ix_cost_hold_state(budget_id,state),
 CHECK(max_minor>=0), CHECK(actual_minor IS NULL OR actual_minor>=0), CHECK(state IN ('HELD','UNKNOWN','SETTLED','RELEASED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_usage_evidence (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, reservation_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, permit_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, claim_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 provider_request_id VARCHAR(160) NULL, normalizer_version VARCHAR(80) NOT NULL, adapter_version VARCHAR(80) NOT NULL,
 evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, evidence_ref VARCHAR(200) NOT NULL, state VARCHAR(24) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6), UNIQUE KEY uq_usage_hash(reservation_id,evidence_hash),
 FOREIGN KEY(reservation_id) REFERENCES quota_reservations(id), FOREIGN KEY(permit_id) REFERENCES model_dispatch_permits(id),
 CHECK(state IN ('VERIFIED','UNKNOWN','CONFLICT'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_usage_lines (
 evidence_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, dimension VARCHAR(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 quantity BIGINT UNSIGNED NOT NULL, PRIMARY KEY(evidence_id,dimension), FOREIGN KEY(evidence_id) REFERENCES billing_usage_evidence(id), CHECK(quantity<=1000000000000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_settlement_records (
 reservation_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, evidence_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL, terminal_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state VARCHAR(16) NOT NULL, uncapped_yc BIGINT UNSIGNED NOT NULL, charged_yc BIGINT UNSIGNED NOT NULL, waived_yc BIGINT UNSIGNED NOT NULL,
 actual_cost_minor DECIMAL(24,8) NOT NULL, released_available_yc BIGINT UNSIGNED NOT NULL, released_expired_yc BIGINT UNSIGNED NOT NULL,
 no_send_proof_ref VARCHAR(200) NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6), FOREIGN KEY(reservation_id) REFERENCES quota_reservations(id),
 FOREIGN KEY(evidence_id) REFERENCES billing_usage_evidence(id), CHECK(uncapped_yc=charged_yc+waived_yc),
 CHECK(actual_cost_minor>=0), CHECK(state IN ('SETTLED','RELEASED')),
 CHECK((state='SETTLED' AND evidence_id IS NOT NULL) OR (state='RELEASED' AND charged_yc=0 AND uncapped_yc=0 AND actual_cost_minor=0 AND no_send_proof_ref IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_recon_links (
 case_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, reservation_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, anomaly_kind VARCHAR(40) NOT NULL,
 version BIGINT UNSIGNED NOT NULL DEFAULT 1, evidence_refs JSON NOT NULL, UNIQUE KEY uq_recon_request_kind(reservation_id,anomaly_kind),
 FOREIGN KEY(case_id) REFERENCES reconciliation_cases(id), FOREIGN KEY(reservation_id) REFERENCES quota_reservations(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE billing_economics_runs (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY, actor_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL, scenario_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 input_json JSON NOT NULL, result_json JSON NOT NULL, created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6), FOREIGN KEY(actor_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Existing allocation order must be backfilled from historical allocation evidence BEFORE making NOT NULL.
-- Never infer historical order from current grant expiry if it has changed.
ALTER TABLE quota_allocations ADD COLUMN allocation_ordinal INT UNSIGNED NULL;
-- After backfill verified: ALTER TABLE quota_allocations MODIFY allocation_ordinal INT UNSIGNED NOT NULL;
-- Add UNIQUE KEY uq_reservation_ordinal(reservation_id,allocation_ordinal) after verified backfill.
-- Compatibility state mapping: verify actual app enums and migrations (R2 DDL does not constrain these states).
-- No DROP or direct update of historical ledger. New rows require non-null ordinal by service validation.
-- Cross-row invariants in INTEGRATION.md are mandatory even when SQL has no CHECK.

CREATE TABLE billing_cost_budget_revisions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 budget_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 version BIGINT UNSIGNED NOT NULL, change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
 cap_minor DECIMAL(24,8) NOT NULL, settled_before DECIMAL(24,8) NOT NULL, overage_moved_minor DECIMAL(24,8) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6), UNIQUE KEY uq_cost_budget_rev(budget_id,version),
 FOREIGN KEY(budget_id) REFERENCES billing_cost_budgets(id), FOREIGN KEY(change_id) REFERENCES owner_change_requests(id),
 CHECK(cap_minor>0 AND settled_before>=0 AND overage_moved_minor>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

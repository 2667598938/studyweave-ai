-- AUTH-A1 contract candidate constraint verification (G02 preparation, NOT implementation).
-- Source: AUTH-A1-R6-constraint-matrix.csv (A6-06 / A6-09 / A6-12) + R9 acceptance A1R9-05.
-- Target: studyweave_a1_contract_probe (isolated probe DB, never studyweave_a0 / production).
-- Purpose: prove the candidate UNIQUE/CHECK/FK/U64 constraints actually behave as
-- the contract claims on a REAL MySQL 8.0.46. Positive + negative cases included.
-- This does NOT freeze the contract and is NOT a production migration.

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS a1_outbox;
DROP TABLE IF EXISTS a1_auth_limit_buckets;
DROP TABLE IF EXISTS a1_auth_sessions;
DROP TABLE IF EXISTS a1_login_identities;
SET FOREIGN_KEY_CHECKS = 1;

-- A6-06: login_identities - identity namespace uniqueness.
CREATE TABLE a1_login_identities (
  environment   VARCHAR(64)     NOT NULL,
  id            BIGINT UNSIGNED NOT NULL,
  provider      VARCHAR(32)     NOT NULL,
  key_digest    CHAR(64)        NOT NULL,
  user_id       BIGINT UNSIGNED NOT NULL,
  active_owner  BIGINT UNSIGNED NULL,
  PRIMARY KEY (environment, id),
  UNIQUE KEY uq_namespace (environment, provider, key_digest),
  UNIQUE KEY uq_active_owner (environment, provider, active_owner),
  UNIQUE KEY uq_env_id_user (environment, id, user_id)
) ENGINE=InnoDB;

-- A6-06: auth_sessions - FK to identity + secret_digest UNIQUE + expiry CHECK.
CREATE TABLE a1_auth_sessions (
  environment         VARCHAR(64)     NOT NULL,
  user_id             BIGINT UNSIGNED NOT NULL,
  identity_ref        BIGINT UNSIGNED NOT NULL,
  identity_generation BIGINT UNSIGNED NOT NULL,
  authz_epoch         BIGINT UNSIGNED NOT NULL,
  secret_digest       CHAR(64)        NOT NULL,
  idle_expires_at     DATETIME(6)     NOT NULL,
  absolute_expires_at DATETIME(6)     NOT NULL,
  PRIMARY KEY (environment, user_id, identity_ref, identity_generation, authz_epoch),
  UNIQUE KEY uq_secret (secret_digest),
  CONSTRAINT fk_identity FOREIGN KEY (environment, identity_ref, user_id)
    REFERENCES a1_login_identities (environment, id, user_id),
  CONSTRAINT ck_expiry CHECK (idle_expires_at <= absolute_expires_at)
) ENGINE=InnoDB;

-- A6-09: auth_limit_buckets - composite PK + CHECK window_end>window_start + U64 cap.
CREATE TABLE a1_auth_limit_buckets (
  environment   VARCHAR(64)     NOT NULL,
  bucket_digest CHAR(64)        NOT NULL,
  window_start  DATETIME(6)     NOT NULL,
  window_end    DATETIME(6)     NOT NULL,
  used          BIGINT UNSIGNED NOT NULL DEFAULT 0,
  held          BIGINT UNSIGNED NOT NULL DEFAULT 0,
  cap           BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (environment, bucket_digest, window_start),
  CONSTRAINT ck_window CHECK (window_end > window_start)
) ENGINE=InnoDB;

-- A6-12: outbox - retained event_key UNIQUE + aggregate version U64 + candidate UNIQUE.
CREATE TABLE a1_outbox (
  event_id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  event_key         CHAR(64)     NOT NULL,
  environment       VARCHAR(64)  NOT NULL,
  aggregate_type    VARCHAR(64)  NOT NULL,
  aggregate_id      VARCHAR(128) NOT NULL,
  aggregate_version BIGINT UNSIGNED NOT NULL,
  event_type        VARCHAR(100) NOT NULL,
  PRIMARY KEY (event_id),
  UNIQUE KEY uq_event_key (event_key),
  UNIQUE KEY uq_aggregate_version (environment, aggregate_type, aggregate_id, aggregate_version, event_type)
) ENGINE=InnoDB;

SELECT 'DDL created: A6-06/A6-09/A6-12 candidate constraints' AS step;

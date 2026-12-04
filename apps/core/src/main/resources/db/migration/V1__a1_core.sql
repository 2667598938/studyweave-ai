-- AUTH-A1 candidate schema (C5 autonomous development, slice S1).
--
-- Status: CANDIDATE implementation, not a frozen production migration.
-- Source contracts (read-only):
--   engineering-spec/product-freeze/reviews/AUTH-A1-R9-physical-map.csv
--   engineering-spec/product-freeze/reviews/AUTH-A1-R6-constraint-matrix.csv
--   engineering-spec/product-freeze/reviews/AUTH-A1-R8-openapi-merged-candidate.json
--
-- Relationship to the G02 probe schema (c4-preparation/WorkBuddy/a1-contract-probe/schema.sql):
--   The probe proved that the candidate UNIQUE/FK/CHECK/U64 constraints behave
--   correctly on real MySQL 8.0.46. This migration keeps those constraint shapes
--   (namespace uniqueness, secret uniqueness, bucket composite PK + window CHECK,
--   outbox event_key UNIQUE + aggregate_version U64) but adapts two things the
--   runtime needs and the probe did not model:
--     1. a stable public ULID per row (API exposes opaque ids, never BIGINT);
--     2. sessions keyed by their own id so one user may hold several sessions
--        (A1R9 replacement flow), instead of the probe's single-row composite PK.
--   The differences are recorded rather than hidden; neither schema is claimed frozen.
--
-- No legacy users.email / users.password_hash column is created anywhere:
-- A1R9-02 requires that legacy columns cannot authorize.

CREATE TABLE a1_users (
  id            BIGINT UNSIGNED NOT NULL,
  environment   VARCHAR(64)     NOT NULL,
  public_id     CHAR(26)        NOT NULL,
  status        VARCHAR(16)     NOT NULL,
  created_at    DATETIME(6)     NOT NULL,
  PRIMARY KEY (environment, id),
  UNIQUE KEY uq_users_public (environment, public_id)
) ENGINE=InnoDB;

-- Identity namespace: one verified email maps to at most one user per environment.
-- key_digest is SHA-256 of the normalized email, so the raw address is not the
-- lookup key and never appears in a unique index.
CREATE TABLE a1_login_identities (
  id             BIGINT UNSIGNED NOT NULL,
  environment    VARCHAR(64)     NOT NULL,
  provider       VARCHAR(32)     NOT NULL,
  key_digest     CHAR(64)        NOT NULL,
  user_id        BIGINT UNSIGNED NOT NULL,
  email_display  VARCHAR(320)    NOT NULL,
  verified_at    DATETIME(6)     NOT NULL,
  created_at     DATETIME(6)     NOT NULL,
  PRIMARY KEY (environment, id),
  UNIQUE KEY uq_identity_namespace (environment, provider, key_digest),
  KEY idx_identity_user (environment, user_id),
  CONSTRAINT fk_identity_user FOREIGN KEY (environment, user_id)
    REFERENCES a1_users (environment, id)
) ENGINE=InnoDB;

-- Email OTP challenges. Only a salted hash of the 6-digit code is stored.
CREATE TABLE a1_email_challenges (
  id             CHAR(26)        NOT NULL,
  environment    VARCHAR(64)     NOT NULL,
  email_digest   CHAR(64)        NOT NULL,
  email_display  VARCHAR(320)    NOT NULL,
  purpose        VARCHAR(32)     NOT NULL,
  code_hash      CHAR(64)        NOT NULL,
  attempts       INT UNSIGNED    NOT NULL DEFAULT 0,
  state          VARCHAR(16)     NOT NULL,
  expires_at     DATETIME(6)     NOT NULL,
  resend_at      DATETIME(6)     NOT NULL,
  created_at     DATETIME(6)     NOT NULL,
  request_key    VARCHAR(128)    NOT NULL,
  PRIMARY KEY (environment, id),
  UNIQUE KEY uq_challenge_request (environment, request_key),
  KEY idx_challenge_email (environment, email_digest, created_at)
) ENGINE=InnoDB;

-- Sessions. secret_digest is SHA-256 of the opaque bearer/cookie secret.
-- version is the U64 exposed to clients; it is stored as BIGINT UNSIGNED so
-- A1R9-05 (max readable, out-of-range rejected) is enforceable in SQL.
CREATE TABLE a1_auth_sessions (
  id                   CHAR(26)        NOT NULL,
  environment          VARCHAR(64)     NOT NULL,
  user_id              BIGINT UNSIGNED NOT NULL,
  identity_id          BIGINT UNSIGNED NOT NULL,
  secret_digest        CHAR(64)        NOT NULL,
  strength             VARCHAR(16)     NOT NULL,
  state                VARCHAR(16)     NOT NULL,
  version              BIGINT UNSIGNED NOT NULL DEFAULT 0,
  idle_expires_at      DATETIME(6)     NOT NULL,
  absolute_expires_at  DATETIME(6)     NOT NULL,
  created_at           DATETIME(6)     NOT NULL,
  revoked_at           DATETIME(6)     NULL,
  PRIMARY KEY (environment, id),
  UNIQUE KEY uq_session_secret (secret_digest),
  KEY idx_session_user (environment, user_id, state),
  CONSTRAINT fk_session_user FOREIGN KEY (environment, user_id)
    REFERENCES a1_users (environment, id),
  CONSTRAINT fk_session_identity FOREIGN KEY (environment, identity_id)
    REFERENCES a1_login_identities (environment, id),
  CONSTRAINT ck_session_expiry CHECK (idle_expires_at <= absolute_expires_at)
) ENGINE=InnoDB;

-- Idempotency receipts. request_key is the client-supplied idempotency key,
-- scoped per environment. A replay must return the ORIGINAL outcome, never a
-- freshly generated secret (A1R9-10).
CREATE TABLE a1_auth_receipts (
  environment          VARCHAR(64)  NOT NULL,
  request_key          VARCHAR(128) NOT NULL,
  request_id           CHAR(26)     NOT NULL,
  command              VARCHAR(16)  NOT NULL,
  state                VARCHAR(16)  NOT NULL,
  result_ref           CHAR(26)     NULL,
  result_code          VARCHAR(64)  NULL,
  original_http_status INT          NULL,
  created_at           DATETIME(6)  NOT NULL,
  PRIMARY KEY (environment, request_key)
) ENGINE=InnoDB;

-- Outbox. event_key is the retained logical key (A1R9-01: unique, id retained).
-- aggregate_version is BIGINT UNSIGNED for the U64 boundary (A1R9-05).
CREATE TABLE a1_outbox (
  event_id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  event_key         CHAR(26)        NOT NULL,
  environment       VARCHAR(64)     NOT NULL,
  aggregate_type    VARCHAR(64)     NOT NULL,
  aggregate_id      CHAR(26)        NOT NULL,
  aggregate_version BIGINT UNSIGNED NOT NULL,
  event_type        VARCHAR(100)    NOT NULL,
  payload           JSON            NOT NULL,
  created_at        DATETIME(6)     NOT NULL,
  PRIMARY KEY (event_id),
  UNIQUE KEY uq_outbox_event_key (event_key),
  UNIQUE KEY uq_outbox_aggregate_version
    (environment, aggregate_type, aggregate_id, aggregate_version, event_type)
) ENGINE=InnoDB;

-- Token buckets. Composite PK prevents two rows for the same window, and the
-- CHECK keeps window_end strictly after window_start (A1R9-03, A1R9-12).
CREATE TABLE a1_auth_limit_buckets (
  environment   VARCHAR(64)     NOT NULL,
  bucket_digest CHAR(64)        NOT NULL,
  window_start  DATETIME(6)     NOT NULL,
  window_end    DATETIME(6)     NOT NULL,
  used          BIGINT UNSIGNED NOT NULL DEFAULT 0,
  held          BIGINT UNSIGNED NOT NULL DEFAULT 0,
  cap           BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (environment, bucket_digest, window_start),
  CONSTRAINT ck_bucket_window CHECK (window_end > window_start)
) ENGINE=InnoDB;

-- AUTH-A1: persist one-time verification proofs (C5 open item).
--
-- A proof used to live in a ConcurrentHashMap, so a restart invalidated every
-- in-flight registration/login and the "single use" guarantee depended on one
-- JVM. The row is created when the challenge is verified and consumed with a
-- conditional UPDATE, which is atomic across restarts and instances.

CREATE TABLE a1_auth_proofs (
  environment   VARCHAR(64) NOT NULL,
  proof_ref     CHAR(64)    NOT NULL,
  email_digest  CHAR(64)    NOT NULL,
  email_display VARCHAR(320) NOT NULL,
  state         VARCHAR(16) NOT NULL,
  expires_at    DATETIME(6) NOT NULL,
  consumed_at   DATETIME(6) NULL,
  created_at    DATETIME(6) NOT NULL,
  PRIMARY KEY (environment, proof_ref),
  KEY idx_proof_expiry (environment, expires_at)
) ENGINE=InnoDB;

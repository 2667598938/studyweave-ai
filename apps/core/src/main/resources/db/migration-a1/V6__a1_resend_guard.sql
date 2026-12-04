-- AUTH-A1 C5-R3-03: resend cooldown must be an atomic per-address claim.
--
-- The previous implementation read the latest challenge's created_at and then
-- inserted a new challenge. Two concurrent issues for the same address could
-- both pass the read and both send. A dedicated guard row gives the cooldown a
-- single lockable object: INSERT IGNORE creates it once, SELECT ... FOR UPDATE
-- serializes callers, and the timestamp is updated only after the check.
--
-- CANDIDATE migration for the isolated A1 schema. No legacy table is touched.

CREATE TABLE a1_auth_resend_guards (
  environment    VARCHAR(64) NOT NULL,
  email_digest   CHAR(64)    NOT NULL,
  purpose        VARCHAR(32) NOT NULL,
  last_issued_at DATETIME(6) NOT NULL,
  PRIMARY KEY (environment, email_digest, purpose)
) ENGINE=InnoDB;

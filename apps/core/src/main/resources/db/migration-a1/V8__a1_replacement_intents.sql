-- AUTH-A1: session replacement intents (AUTH-01 Q5 / AUTH-A1-R3).
--
-- When an account already holds ten live sessions, a completed login must not
-- mint an eleventh session and must not silently revoke anything. It returns a
-- limited-purpose replacement intent plus the user's own session list; the user
-- explicitly selects one session, and Core revokes it and creates the new
-- session in one transaction. Cancelling has no side effect.

CREATE TABLE a1_auth_replacement_intents (
  environment     VARCHAR(64)     NOT NULL,
  replacement_ref CHAR(64)        NOT NULL,
  user_id         BIGINT UNSIGNED NOT NULL,
  identity_id     BIGINT UNSIGNED NOT NULL,
  keep_signed_in  TINYINT(1)      NOT NULL DEFAULT 0,
  state           VARCHAR(16)     NOT NULL,
  expires_at      DATETIME(6)     NOT NULL,
  created_at      DATETIME(6)     NOT NULL,
  consumed_at     DATETIME(6)     NULL,
  PRIMARY KEY (environment, replacement_ref),
  KEY idx_replacement_user (environment, user_id, state),
  CONSTRAINT fk_replacement_user FOREIGN KEY (environment, user_id)
    REFERENCES a1_users (environment, id),
  CONSTRAINT fk_replacement_identity FOREIGN KEY (environment, identity_id)
    REFERENCES a1_login_identities (environment, id)
) ENGINE=InnoDB;

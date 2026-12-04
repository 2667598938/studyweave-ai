-- AUTH-A1 C5-R6-02: one lockable row per identity namespace.
--
-- register() inserts the user row and then the identity row. Two different
-- valid proofs for the same address could both pass the "identity does not
-- exist" check; the loser then hit the unique key uq_identity_namespace and
-- returned ALREADY_CREATED while its own user row stayed committed: an account
-- with no login identity, unable to authenticate and unable to register again.
--
-- uq_identity_namespace already makes the namespace unique, so the missing
-- piece is a serialization point that exists BEFORE the existence check. This
-- table is that point: INSERT IGNORE creates it, SELECT ... FOR UPDATE holds it
-- for the rest of the registration transaction, and the existence check plus
-- both inserts happen under that lock.
--
-- No product data lives here; the row is created on first registration attempt
-- for an address and is never a credential.

CREATE TABLE a1_auth_identity_claims (
  environment  VARCHAR(64) NOT NULL,
  provider     VARCHAR(32) NOT NULL,
  key_digest   CHAR(64)    NOT NULL,
  created_at   DATETIME(6) NOT NULL,
  PRIMARY KEY (environment, provider, key_digest)
) ENGINE=InnoDB;

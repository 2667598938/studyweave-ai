-- AUTH-A1 C5-R5-03: store only a digest of the one-time proof credential.
--
-- The proof_ref sent to the client is a bearer credential. Persisting it raw
-- meant a database reader could redeem it. The candidate tables are rebuilt
-- with proof_digest = SHA-256("proof:" + proof_ref) as the only lookup key;
-- no raw credential is stored. This is a candidate-only schema, never deployed,
-- so rebuilding the two empty-at-rest tables is preferable to leaving two
-- parallel key shapes behind.

DROP TABLE IF EXISTS a1_auth_proof_consumptions;
DROP TABLE IF EXISTS a1_auth_proofs;

CREATE TABLE a1_auth_proofs (
  environment   VARCHAR(64)  NOT NULL,
  proof_digest  CHAR(64)     NOT NULL,
  email_digest  CHAR(64)     NOT NULL,
  email_display VARCHAR(320) NOT NULL,
  state         VARCHAR(16)  NOT NULL,
  expires_at    DATETIME(6)  NOT NULL,
  consumed_at   DATETIME(6)  NULL,
  created_at    DATETIME(6)  NOT NULL,
  PRIMARY KEY (environment, proof_digest),
  KEY idx_proof_expiry (environment, expires_at)
) ENGINE=InnoDB;

CREATE TABLE a1_auth_proof_consumptions (
  environment   VARCHAR(64) NOT NULL,
  proof_digest  CHAR(64)    NOT NULL,
  consumed_at   DATETIME(6) NOT NULL,
  PRIMARY KEY (environment, proof_digest)
) ENGINE=InnoDB;

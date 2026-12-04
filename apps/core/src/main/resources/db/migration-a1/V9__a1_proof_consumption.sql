-- AUTH-A1: proof consumption ledger + receipt state width.
--
-- 1) Consuming a proof with an UPDATE of the proof row is not portable: under
--    REPEATABLE READ MariaDB can raise "Record has changed since last read"
--    instead of reporting 0 affected rows when two verifications race. A plain
--    INSERT into a ledger keyed by (environment, proof_ref) is atomic on both
--    MySQL and MariaDB: the second insert fails with a duplicate key, which is
--    exactly the "already consumed" answer.
-- 2) REPLACEMENT_REQUIRED is 21 characters and does not fit the original
--    VARCHAR(16) receipt state column.

CREATE TABLE a1_auth_proof_consumptions (
  environment VARCHAR(64) NOT NULL,
  proof_ref   CHAR(64)    NOT NULL,
  consumed_at DATETIME(6) NOT NULL,
  PRIMARY KEY (environment, proof_ref)
) ENGINE=InnoDB;

ALTER TABLE a1_auth_receipts
  MODIFY COLUMN state VARCHAR(32) NOT NULL;

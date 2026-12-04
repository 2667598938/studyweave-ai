-- AUTH-A1 C5-R6-01: digest-only proof storage WITHOUT dropping existing data.
--
-- The previous version of this script dropped and recreated a1_auth_proofs and
-- a1_auth_proof_consumptions. On any database that already held an open proof or
-- consumption-audit rows that destroyed them, and because MySQL DDL is not
-- transactional an interruption in the middle left the schema half-migrated
-- with no recoverable state. Audit C5-R6-01 (P1) rejected that shape for the
-- formal upgrade path.
--
-- This version converts in place. Every statement touches exactly one table and
-- is either a pure metadata change or a deterministic conversion:
--
--   proof_digest = SHA2(CONCAT('proof:', proof_ref), 256)
--
-- which is the same digest AuthService computes when a client presents a proof,
-- so a proof issued before the migration stays redeemable and the consumption
-- ledger keeps every row. The raw credential column is dropped only after the
-- digest column is NOT NULL and carries the converted value.
--
-- Rehearsal evidence: A1MigrationRehearsalTest seeds a V9-shaped schema with
-- live proofs and ledger rows, migrates to the current head and asserts the
-- row counts and digests survive.

ALTER TABLE a1_auth_proofs
  ADD COLUMN proof_digest CHAR(64) NULL AFTER environment;

UPDATE a1_auth_proofs
   SET proof_digest = SHA2(CONCAT('proof:', proof_ref), 256);

ALTER TABLE a1_auth_proofs
  MODIFY COLUMN proof_digest CHAR(64) NOT NULL;

ALTER TABLE a1_auth_proofs
  DROP PRIMARY KEY,
  ADD PRIMARY KEY (environment, proof_digest);

ALTER TABLE a1_auth_proofs
  DROP COLUMN proof_ref;

ALTER TABLE a1_auth_proof_consumptions
  ADD COLUMN proof_digest CHAR(64) NULL AFTER environment;

UPDATE a1_auth_proof_consumptions
   SET proof_digest = SHA2(CONCAT('proof:', proof_ref), 256);

ALTER TABLE a1_auth_proof_consumptions
  MODIFY COLUMN proof_digest CHAR(64) NOT NULL;

ALTER TABLE a1_auth_proof_consumptions
  DROP PRIMARY KEY,
  ADD PRIMARY KEY (environment, proof_digest);

ALTER TABLE a1_auth_proof_consumptions
  DROP COLUMN proof_ref;

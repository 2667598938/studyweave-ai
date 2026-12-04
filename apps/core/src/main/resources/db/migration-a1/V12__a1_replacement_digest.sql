-- AUTH-A1 C5-R6-04 / R5-05: store the replacement credential as a digest only.
--
-- a1_auth_replacement_intents.replacement_ref held the raw bearer credential,
-- and a1_auth_receipts.result_ref repeated it for the login command. Masking
-- one public GET did not remove the credential from the tables, so a database
-- reader could redeem the intent (revoke one of the user's sessions and mint a
-- new one).
--
-- Both locations now hold SHA2(CONCAT('replacement:', replacement_ref), 256).
-- The raw ref exists only in the response that created it; a replayed login
-- re-arms the same intent with a fresh ref (AuthService.rotateReplacementRef)
-- instead of reading a stored one. Existing intents are converted in place so
-- an in-flight replacement is not lost on upgrade.

ALTER TABLE a1_auth_replacement_intents
  ADD COLUMN replacement_digest CHAR(64) NULL AFTER environment;

UPDATE a1_auth_replacement_intents
   SET replacement_digest = SHA2(CONCAT('replacement:', replacement_ref), 256);

ALTER TABLE a1_auth_replacement_intents
  MODIFY COLUMN replacement_digest CHAR(64) NOT NULL;

ALTER TABLE a1_auth_replacement_intents
  DROP PRIMARY KEY,
  ADD PRIMARY KEY (environment, replacement_digest);

ALTER TABLE a1_auth_replacement_intents
  DROP COLUMN replacement_ref;

-- result_ref is CHAR(26): enough for a ULID, too short for the 64-char digest.
ALTER TABLE a1_auth_receipts
  MODIFY COLUMN result_ref CHAR(64) NULL;

-- AUTH-A1 idempotency hardening (C5 audit A1-06).
--
-- A receipt was previously keyed only by (environment, request_key). Two
-- different commands, or the same command with a different body, could reuse a
-- key and receive someone else's outcome. The request digest binds a receipt to
-- the exact command payload, and the command column already records the type.
--
-- Existing rows get NULL: they predate the binding and are treated as
-- "unbound" rather than silently trusted.

ALTER TABLE a1_auth_receipts
  ADD COLUMN request_digest CHAR(64) NULL AFTER command;

CREATE INDEX idx_receipt_command ON a1_auth_receipts (environment, command);

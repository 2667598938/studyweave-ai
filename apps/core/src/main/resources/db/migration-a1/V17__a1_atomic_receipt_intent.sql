-- Existing UNKNOWN receipts may have been produced by autocommit operations.
-- Only new intents whose business effects share the receipt's transaction can
-- safely resume when the row lock is available and the outcome is still UNKNOWN.
ALTER TABLE a1_auth_receipts
  ADD COLUMN atomic_work BOOLEAN NOT NULL DEFAULT FALSE;

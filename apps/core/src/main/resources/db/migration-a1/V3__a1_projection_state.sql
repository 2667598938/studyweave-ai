-- AUTH-A1 projection state and gap log (C5 candidate, slice S3).
--
-- A1R9-18: when an event is missing, the consumer must fall back to an
-- authoritative snapshot instead of applying the next event blindly, and must
-- never resurrect a revoked state from a stale event.
-- A1R9-19: an event whose version is not newer than what was already applied
-- must produce no new authoritative side effect.
--
-- a1_projection_state records the highest version applied per aggregate, so the
-- relay can classify every delivery as old (<= applied), next (== applied + 1)
-- or gap (> applied + 1).
--
-- a1_projection_gap records gaps that were detected but not applied. A row here
-- is evidence that the relay refused to guess; the caller must reconcile against
-- the authoritative table before the gap can be closed.

CREATE TABLE a1_projection_state (
  consumer          VARCHAR(64)     NOT NULL,
  aggregate_type    VARCHAR(64)     NOT NULL,
  aggregate_id      CHAR(26)        NOT NULL,
  applied_version   BIGINT UNSIGNED NOT NULL,
  updated_at        DATETIME(6)     NOT NULL,
  PRIMARY KEY (consumer, aggregate_type, aggregate_id)
) ENGINE=InnoDB;

CREATE TABLE a1_projection_gap (
  consumer          VARCHAR(64)     NOT NULL,
  aggregate_type    VARCHAR(64)     NOT NULL,
  aggregate_id      CHAR(26)        NOT NULL,
  expected_version  BIGINT UNSIGNED NOT NULL,
  received_version  BIGINT UNSIGNED NOT NULL,
  event_key         CHAR(26)        NOT NULL,
  detected_at       DATETIME(6)     NOT NULL,
  PRIMARY KEY (consumer, event_key)
) ENGINE=InnoDB;

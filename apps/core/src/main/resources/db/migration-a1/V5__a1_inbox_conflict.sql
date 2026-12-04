-- AUTH-A1 inbox payload conflict log (C5 audit A1-07).
--
-- INSERT IGNORE made a duplicate event_key silently "already processed" even if
-- the incoming payload differed from what was projected. That is a real
-- correctness hole: the same event id with different content must never be
-- treated as a replay.
--
-- This table records such a collision. The projection is not overwritten; the
-- conflict stays visible until an operator reconciles it.

CREATE TABLE a1_inbox_conflict (
  consumer        VARCHAR(64) NOT NULL,
  event_key       CHAR(26)    NOT NULL,
  stored_digest   CHAR(64)    NOT NULL,
  incoming_digest CHAR(64)    NOT NULL,
  detected_at     DATETIME(6) NOT NULL,
  PRIMARY KEY (consumer, event_key, incoming_digest)
) ENGINE=InnoDB;

-- AUTH-A1 inbox projection (C5 candidate, slice S2).
--
-- A1R9-17 requires that duplicate events are de-duplicated atomically between
-- the inbox row and the projection. The primary key is (consumer, event_key),
-- so a second delivery of the same event for the same consumer cannot insert a
-- second row; the relay uses INSERT IGNORE and only counts a row it actually
-- created. Multiple consumers may each process the same event once.
--
-- payload_digest is stored so a reviewer can prove the projection was derived
-- from the exact payload bytes, without storing the payload again.

CREATE TABLE a1_inbox (
  consumer        VARCHAR(64) NOT NULL,
  event_key       CHAR(26)    NOT NULL,
  payload_digest  CHAR(64)    NOT NULL,
  processed_at    DATETIME(6) NOT NULL,
  PRIMARY KEY (consumer, event_key)
) ENGINE=InnoDB;

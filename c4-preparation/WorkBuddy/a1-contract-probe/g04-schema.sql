-- AUTH-A1 G04 event-transaction probe schema (preparation, NOT frozen implementation).
-- Target: studyweave_a1_contract_probe only. Synthetic data.
-- Source: P6-A1-CONSUMER-CONTRACT.csv (atomicity: projection + inbox same txn).
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS a1_event_inbox;
DROP TABLE IF EXISTS a1_projection;
DROP TABLE IF EXISTS a1_outbox_v2;
SET FOREIGN_KEY_CHECKS = 1;

-- Outbox: producer writes event inside its business transaction.
CREATE TABLE a1_outbox_v2 (
  event_key     CHAR(64) NOT NULL,
  event_type    VARCHAR(100) NOT NULL,
  aggregate_id  VARCHAR(128) NOT NULL,
  payload_json  JSON NOT NULL,
  PRIMARY KEY (event_key)
) ENGINE=InnoDB;

-- Inbox: consumer dedup key = (consumer, event_key); atomic with projection.
CREATE TABLE a1_event_inbox (
  consumer   VARCHAR(64) NOT NULL,
  event_key  CHAR(64) NOT NULL,
  payload_digest CHAR(128) NOT NULL,
  processed_at DATETIME(6) NOT NULL,
  PRIMARY KEY (consumer, event_key)
) ENGINE=InnoDB;

-- Projection: derived state; updated in the SAME transaction as inbox insert.
CREATE TABLE a1_projection (
  consumer   VARCHAR(64) NOT NULL,
  user_id    VARCHAR(128) NOT NULL,
  last_event CHAR(64) NOT NULL,
  state      VARCHAR(64) NOT NULL,
  PRIMARY KEY (consumer, user_id)
) ENGINE=InnoDB;

SELECT 'G04 schema created' AS step;

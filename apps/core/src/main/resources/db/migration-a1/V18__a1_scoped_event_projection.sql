-- Unscoped legacy cursors and gaps remain as evidence under the empty scope.
-- New cursors start from retained events or a versioned authority snapshot.
CREATE TABLE IF NOT EXISTS a1_projection_relay_lock (
  environment VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  consumer VARCHAR(64) NOT NULL,
  PRIMARY KEY (environment, consumer)
) ENGINE=InnoDB;

SET @ddl = (SELECT IF(COUNT(*) = 0, CONCAT(
  'ALTER TABLE a1_inbox ADD COLUMN environment VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL DEFAULT '''', ',
  'ADD COLUMN outcome VARCHAR(20) NOT NULL DEFAULT ''LEGACY'', ',
  'DROP PRIMARY KEY, ADD PRIMARY KEY (environment, consumer, event_key)'), 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_inbox' AND column_name='environment');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0, CONCAT(
  'ALTER TABLE a1_inbox_conflict ADD COLUMN environment VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL DEFAULT '''', ',
  'DROP PRIMARY KEY, ADD PRIMARY KEY (environment, consumer, event_key, incoming_digest)'), 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_inbox_conflict' AND column_name='environment');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0, CONCAT(
  'ALTER TABLE a1_projection_state ADD COLUMN environment VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL DEFAULT '''', ',
  'ADD COLUMN applied_source VARCHAR(20) NOT NULL DEFAULT ''LEGACY'', ADD COLUMN snapshot_state VARCHAR(16) NULL, ',
  'DROP PRIMARY KEY, ADD PRIMARY KEY (environment, consumer, aggregate_type, aggregate_id)'), 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_projection_state' AND column_name='environment');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0, CONCAT(
  'ALTER TABLE a1_projection_gap ADD COLUMN environment VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL DEFAULT '''', ',
  'ADD COLUMN resolved_at DATETIME(6) NULL, ADD COLUMN resolution VARCHAR(20) NULL, ',
  'DROP PRIMARY KEY, ADD PRIMARY KEY (environment, consumer, event_key)'), 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_projection_gap' AND column_name='environment');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- The old unique event identifier provides scope only for individually matched
-- inbox evidence. A legacy observation is not evidence of a contiguous cursor.
UPDATE a1_inbox i JOIN (
  SELECT event_key, MIN(environment) AS environment FROM a1_outbox
  GROUP BY event_key HAVING COUNT(*) = 1
) o ON o.event_key=i.event_key
SET i.environment=o.environment WHERE i.environment='' AND o.environment<>'';

UPDATE a1_inbox_conflict i JOIN (
  SELECT event_key, MIN(environment) AS environment FROM a1_outbox
  GROUP BY event_key HAVING COUNT(*) = 1
) o ON o.event_key=i.event_key
SET i.environment=o.environment WHERE i.environment='' AND o.environment<>'';

SET @ddl = (SELECT IF(COUNT(*) = 1, CONCAT(
  'ALTER TABLE a1_outbox MODIFY COLUMN environment VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL, ',
  'DROP INDEX uq_outbox_event_key, ADD UNIQUE KEY uq_outbox_scoped_event_key (environment, event_key), ',
  'ADD INDEX idx_outbox_scoped_poll (environment, event_id)'), 'SELECT 1')
  FROM information_schema.statistics WHERE table_schema=DATABASE() AND table_name='a1_outbox' AND index_name='uq_outbox_event_key');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0,
  'ALTER TABLE a1_users ADD COLUMN projection_event_version BIGINT UNSIGNED NOT NULL DEFAULT 0', 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_users' AND column_name='projection_event_version');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0,
  'ALTER TABLE a1_auth_sessions ADD COLUMN projection_event_version BIGINT UNSIGNED NOT NULL DEFAULT 0', 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_auth_sessions' AND column_name='projection_event_version');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- Seed only authority rows corroborated by their own retained event and state.
UPDATE a1_users u JOIN a1_outbox o
  ON BINARY u.environment=BINARY o.environment AND u.public_id=o.aggregate_id
SET u.projection_event_version=1
WHERE u.projection_event_version=0 AND u.status='ACTIVE' AND o.aggregate_type='USER'
  AND o.aggregate_version=1 AND o.event_type='USER_REGISTERED';

UPDATE a1_auth_sessions s JOIN a1_outbox o
  ON BINARY s.environment=BINARY o.environment AND s.id=o.aggregate_id
SET s.projection_event_version=o.aggregate_version
WHERE s.projection_event_version=0 AND o.aggregate_type='SESSION'
  AND ((s.state='ACTIVE' AND o.aggregate_version=1 AND o.event_type='SESSION_CREATED')
    OR (s.state='REVOKED' AND o.aggregate_version=2 AND o.event_type='SESSION_REVOKED'));

-- C5-R8 (R8-01 / R8-10 / R8-11): authoritative completion evidence and
-- atomic, request-bound idempotency for plan writes.
--
-- 1) plan_receipts previously identified only (user, key, command). Replaying
--    the same key with a DIFFERENT task or spent_seconds returned the old
--    result, and two concurrent requests could both observe "no receipt",
--    update two different TODO tasks and then INSERT IGNORE a single receipt.
--    The receipt now carries a SHA-256 request fingerprint and the resource id
--    is unique per command, so the service can:
--      - atomically CLAIM a key (INSERT ... once, inside the transaction);
--      - reject same-key/different-body with 409 REQUEST_KEY_REUSED;
--      - replay the stored result only for the identical normalized request.
--
-- 2) focus_segments is the server-side authority for timer evidence. The
--    client supplies a random segment id, its mode and the exact whole seconds
--    the user confirmed; the server records it ONCE per (environment, user,
--    segment_id) and binds it to at most ONE task. A copied/relocalised segment
--    therefore cannot be credited to a second task. This does not make the
--    client clock trustworthy: it prevents accidental or duplicate binding,
--    and manual declarations remain a separate source.
--
-- 3) plan_tasks had independent user and goal FKs, so the database allowed
--    user A's task to reference user B's goal even though the API checks. The
--    goal natural key (environment, id, user_id) and a composite task FK make
--    task owner == goal owner an invariant. The migration first checks for
--    existing cross-owner rows and aborts without deleting or "repairing"
--    them, then adds the new FK BEFORE dropping the old goal FK (R8-11; the
--    add-first ordering avoids the constraint-free window criticised in
--    R8-08).
--
-- Every DDL step is conditional on current schema state (C5-R7-10 pattern) so
-- an interrupted run resumes by re-running the script. The data-check steps
-- fail hard on real invariant violations instead of silently changing data.
-- A1MigrationFaultInjectionTest covers each schema boundary of this script.

-- ---------------------------------------------------------------- receipts

SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE plan_receipts ADD COLUMN request_hash CHAR(64) NULL AFTER command',
    'SELECT 1')
    FROM information_schema.columns
    WHERE table_schema = DATABASE() AND table_name = 'plan_receipts'
      AND column_name = 'request_hash');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- Existing receipts predate body binding: leave their hash NULL. They are
-- legacy rows; the service treats NULL as "unbound" and only replays them when
-- the resource and command match (see PlanService.replay).
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE plan_receipts ADD COLUMN resource_id CHAR(26) NULL AFTER request_hash',
    'SELECT 1')
    FROM information_schema.columns
    WHERE table_schema = DATABASE() AND table_name = 'plan_receipts'
      AND column_name = 'resource_id');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- One command result per resource for completion receipts: two different
-- request keys completing the same task must not produce two successful
-- effects. resource_id is NULL for goal.create, and MySQL/MariaDB unique
-- indexes allow multiple NULLs, so unrelated goal creations are unaffected.
-- Existing completion receipts (if any) are one per task in normal operation;
-- if the old race left duplicates, the migration aborts for investigation
-- rather than deleting audit rows.
SET @bad = (SELECT COUNT(*) FROM (
    SELECT environment, user_id, command, resource_id, COUNT(*) AS c
      FROM plan_receipts
     WHERE resource_id IS NOT NULL
     GROUP BY environment, user_id, command, resource_id
    HAVING COUNT(*) > 1) dup);
SET @ddl = IF(@bad = 0, 'SELECT 1',
    'SELECT * FROM __studyweave_invariant_violation_duplicate_resource_receipts__');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE plan_receipts ADD UNIQUE KEY uq_receipt_command_resource (environment, user_id, command, resource_id)',
    'SELECT 1')
    FROM information_schema.statistics
    WHERE table_schema = DATABASE() AND table_name = 'plan_receipts'
      AND index_name = 'uq_receipt_command_resource');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- --------------------------------------------------------- focus segments

CREATE TABLE IF NOT EXISTS plan_focus_segments (
  environment   VARCHAR(64)  NOT NULL,
  user_id       BIGINT UNSIGNED NOT NULL,
  segment_id    CHAR(36)      NOT NULL,
  source        VARCHAR(16)  NOT NULL,
  mode          VARCHAR(16)  NOT NULL,
  seconds       INT UNSIGNED NOT NULL,
  task_id       CHAR(26)     NULL,
  request_key   VARCHAR(128) NOT NULL,
  created_at    DATETIME(6)  NOT NULL,
  consumed_at   DATETIME(6)  NULL,
  PRIMARY KEY (environment, user_id, segment_id),
  KEY idx_segment_task (environment, task_id),
  CONSTRAINT fk_segment_user FOREIGN KEY (environment, user_id)
    REFERENCES a1_users (environment, id)
) ENGINE=InnoDB;

-- --------------------------------------------------- task/goal ownership

-- Fail hard on existing cross-owner tasks rather than deleting or reassigning.
SET @bad = (SELECT COUNT(*) FROM plan_tasks t
    LEFT JOIN plan_goals g
      ON g.environment = t.environment AND g.id = t.goal_id AND g.user_id = t.user_id
    WHERE g.id IS NULL);
SET @ddl = IF(@bad = 0, 'SELECT 1',
    'SELECT * FROM __studyweave_invariant_violation_task_goal_owner_mismatch__');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- Natural key on goals for the composite reference.
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE plan_goals ADD UNIQUE KEY uq_goal_user_pair (environment, id, user_id)',
    'SELECT 1')
    FROM information_schema.statistics
    WHERE table_schema = DATABASE() AND table_name = 'plan_goals'
      AND index_name = 'uq_goal_user_pair');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- Matching index on tasks before adding the composite FK.
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE plan_tasks ADD KEY idx_task_goal_user (environment, goal_id, user_id)',
    'SELECT 1')
    FROM information_schema.statistics
    WHERE table_schema = DATABASE() AND table_name = 'plan_tasks'
      AND index_name = 'idx_task_goal_user');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- Add the strict composite FK FIRST: from this point on no writer can create
-- a cross-owner task, even while the legacy FK still exists.
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE plan_tasks ADD CONSTRAINT fk_task_goal_user FOREIGN KEY (environment, goal_id, user_id) REFERENCES plan_goals (environment, id, user_id)',
    'SELECT 1')
    FROM information_schema.table_constraints
    WHERE table_schema = DATABASE() AND table_name = 'plan_tasks'
      AND constraint_name = 'fk_task_goal_user' AND constraint_type = 'FOREIGN KEY');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- Only then remove the weaker goal-only FK.
SET @ddl = (SELECT IF(COUNT(*) > 0,
    'ALTER TABLE plan_tasks DROP FOREIGN KEY fk_task_goal',
    'SELECT 1')
    FROM information_schema.table_constraints
    WHERE table_schema = DATABASE() AND table_name = 'plan_tasks'
      AND constraint_name = 'fk_task_goal' AND constraint_type = 'FOREIGN KEY');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

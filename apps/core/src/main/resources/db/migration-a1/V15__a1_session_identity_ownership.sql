-- AUTH-A1 C5-R7-DB-01 (audit C5-TX/EV/DB report): session and replacement
-- intent rows carried independent foreign keys to users and identities, so the
-- database allowed user_id=A / identity_id=B (same environment) even though
-- AuthService always creates them together. The application filters by user,
-- but the invariant must not depend on every future writer remembering it.
--
-- Fix: give a1_login_identities the natural key (environment, id, user_id),
-- which is unique because id is already the primary key prefix, then replace
-- the two single-column identity FKs with composite
-- (environment, identity_id, user_id) FKs. The same user_id is therefore
-- forced to match the identity's owning user. The user FKs stay as they are.
--
-- Existing data is checked first: if any mismatched row exists the migration
-- aborts (the prepared statement references a deliberately missing table)
-- instead of deleting or silently "repairing" it. No formal deployment exists
-- yet (A1 not accepted); a failing check is a real incident to investigate.
--
-- C5-R7-10 pattern: each DDL step is conditional on the current schema state,
-- so an interruption between statements recovers by re-running the script.
--
-- C5-R8-08: the previous order dropped the old identity FK BEFORE adding the
-- composite one, leaving a window in which sessions could be written with a
-- mismatched (user, identity). The order is now ADD the composite FK first and
-- only then DROP the old one. Both constraints overlap during the upgrade;
-- every row therefore stays identity-checked throughout.
--
-- A1MigrationFaultInjectionTest covers every schema boundary of V10, V12 and
-- V16; V15's own boundaries are covered by the V15 rehearsal in the same test
-- class (R8-09).

-- 1) Fail hard if any session links a user to another user's identity.
SET @bad = (SELECT COUNT(*) FROM a1_auth_sessions s
    LEFT JOIN a1_login_identities i
      ON i.environment = s.environment AND i.id = s.identity_id AND i.user_id = s.user_id
    WHERE i.id IS NULL);
SET @ddl = IF(@bad = 0, 'SELECT 1',
    'SELECT * FROM __studyweave_invariant_violation_session_identity_mismatch__');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 2) Same check for replacement intents.
SET @bad = (SELECT COUNT(*) FROM a1_auth_replacement_intents r
    LEFT JOIN a1_login_identities i
      ON i.environment = r.environment AND i.id = r.identity_id AND i.user_id = r.user_id
    WHERE i.id IS NULL);
SET @ddl = IF(@bad = 0, 'SELECT 1',
    'SELECT * FROM __studyweave_invariant_violation_replacement_identity_mismatch__');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 3) Referenced natural key for the composite FKs.
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE a1_login_identities ADD UNIQUE KEY uq_identity_user_pair (environment, id, user_id)',
    'SELECT 1')
    FROM information_schema.statistics
    WHERE table_schema = DATABASE() AND table_name = 'a1_login_identities'
      AND index_name = 'uq_identity_user_pair');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 4) sessions: index matching the referencing FK column order.
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE a1_auth_sessions ADD KEY idx_session_identity_user (environment, identity_id, user_id)',
    'SELECT 1')
    FROM information_schema.statistics
    WHERE table_schema = DATABASE() AND table_name = 'a1_auth_sessions'
      AND index_name = 'idx_session_identity_user');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 5) sessions: enforce (identity_id, user_id) ownership BEFORE removing the
--    weaker identity-only FK (R8-08 add-first ordering).
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE a1_auth_sessions ADD CONSTRAINT fk_session_identity_user FOREIGN KEY (environment, identity_id, user_id) REFERENCES a1_login_identities (environment, id, user_id)',
    'SELECT 1')
    FROM information_schema.table_constraints
    WHERE table_schema = DATABASE() AND table_name = 'a1_auth_sessions'
      AND constraint_name = 'fk_session_identity_user' AND constraint_type = 'FOREIGN KEY');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 6) sessions: only now drop the old identity-only FK.
SET @ddl = (SELECT IF(COUNT(*) > 0,
    'ALTER TABLE a1_auth_sessions DROP FOREIGN KEY fk_session_identity',
    'SELECT 1')
    FROM information_schema.table_constraints
    WHERE table_schema = DATABASE() AND table_name = 'a1_auth_sessions'
      AND constraint_name = 'fk_session_identity' AND constraint_type = 'FOREIGN KEY');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 7) replacement intents: index matching the referencing FK column order.
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE a1_auth_replacement_intents ADD KEY idx_replacement_identity_user (environment, identity_id, user_id)',
    'SELECT 1')
    FROM information_schema.statistics
    WHERE table_schema = DATABASE() AND table_name = 'a1_auth_replacement_intents'
      AND index_name = 'idx_replacement_identity_user');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 8) replacement intents: add the strict composite FK first...
SET @ddl = (SELECT IF(COUNT(*) = 0,
    'ALTER TABLE a1_auth_replacement_intents ADD CONSTRAINT fk_replacement_identity_user FOREIGN KEY (environment, identity_id, user_id) REFERENCES a1_login_identities (environment, id, user_id)',
    'SELECT 1')
    FROM information_schema.table_constraints
    WHERE table_schema = DATABASE() AND table_name = 'a1_auth_replacement_intents'
      AND constraint_name = 'fk_replacement_identity_user' AND constraint_type = 'FOREIGN KEY');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

-- 9) ...only then drop the old identity-only FK.
SET @ddl = (SELECT IF(COUNT(*) > 0,
    'ALTER TABLE a1_auth_replacement_intents DROP FOREIGN KEY fk_replacement_identity',
    'SELECT 1')
    FROM information_schema.table_constraints
    WHERE table_schema = DATABASE() AND table_name = 'a1_auth_replacement_intents'
      AND constraint_name = 'fk_replacement_identity' AND constraint_type = 'FOREIGN KEY');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

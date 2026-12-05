package com.studyweave.a1;

import org.flywaydb.core.Flyway;
import org.flywaydb.core.api.MigrationVersion;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

/**
 * C5-R8-08/R8-09: V15 and V16 migration-boundary rehearsals.
 *
 * V15 swaps single-column identity FKs for composite (identity_id, user_id)
 * FKs. The swap is add-first so no constraint-free window exists; this test
 * interrupts the script at every schema change and proves re-run recovery,
 * then proves a mismatched session is rejected both before and after.
 *
 * V16 adds request hashes/resource ids, the focus-segment table and the
 * task→goal composite ownership FK. Its boundaries are exercised the same
 * way, including the pre-existing cross-owner data check and the composite
 * FK's rejection of a cross-owner task at the database level.
 *
 * Requires STUDYWEAVE_DB_* and CREATE on studyweave_migtest*; skipped (never
 * faked) otherwise.
 */
class A1PlanOwnershipMigrationTest {

    private static final String PREFIX = "studyweave_migtest_";

    @Test
    void v15InterruptedAtEverySchemaChangeRecoversAndKeepsOwnershipEnforced() throws Exception {
        List<String> statements = statements(resource("db/migration-a1/V15__a1_session_identity_ownership.sql"));
        List<Integer> boundaries = executeBoundaries(statements);
        assertThat(boundaries).as("V15 has 7 DDL schema-change steps").hasSize(7);

        for (int applied : withEdges(boundaries, statements.size())) {
            try (Schema schema = new Schema()) {
                schema.migrateTo("14");
                schema.seedUsersAndIdentity();
                schema.seedSession();
                schema.applyPrefix(statements.subList(0, applied));
                schema.migrateHead();
                schema.assertV15FinalState();
            }
        }
    }

    @Test
    void v15RejectsExistingCrossOwnerSessionInsteadOfDeletingIt() throws Exception {
        try (Schema schema = new Schema()) {
            schema.migrateTo("14");
            schema.seedUsersAndIdentity();
            schema.seedSecondIdentity();
            schema.seedMismatchedSession();
            // The invariant check references a deliberately missing table and
            // must fail loudly; the row must still exist untouched.
            org.junit.jupiter.api.Assertions.assertThrows(Exception.class, schema::migrateHead);
            try (Connection c = schema.connect(); Statement s = c.createStatement()) {
                assertThat(count(s, "SELECT COUNT(*) FROM a1_auth_sessions WHERE environment='migtest'"))
                        .as("mismatched data is never silently deleted").isEqualTo(1);
            }
        }
    }

    @Test
    void v16InterruptedAtEverySchemaChangeRecoversAndEnforcesTaskGoalOwner() throws Exception {
        List<String> statements = statements(
                resource("db/migration-a1/V16__plan_evidence_receipts_ownership.sql"));
        List<Integer> boundaries = executeBoundaries(statements);
        // ADD hash, ADD resource, unique key, CREATE segments, goal pair,
        // task index, composite FK add, old FK drop = 7 DDL changes.
        assertThat(boundaries).as("V16 DDL steps").hasSize(7);

        for (int applied : withEdges(boundaries, statements.size())) {
            try (Schema schema = new Schema()) {
                schema.migrateTo("15");
                schema.seedPlanOwnerData();
                schema.applyPrefix(statements.subList(0, applied));
                schema.migrateHead();
                schema.assertV16FinalState();
            }
        }
    }

    @Test
    void v16RejectsExistingCrossOwnerTask() throws Exception {
        try (Schema schema = new Schema()) {
            schema.migrateTo("15");
            schema.seedPlanOwnerData();
            schema.seedCrossOwnerTask();
            org.junit.jupiter.api.Assertions.assertThrows(Exception.class, schema::migrateHead);
            try (Connection c = schema.connect(); Statement s = c.createStatement()) {
                assertThat(count(s, "SELECT COUNT(*) FROM plan_tasks WHERE title='cross-owner'"))
                        .as("cross-owner task is not silently reassigned or deleted").isEqualTo(1);
            }
        }
    }

    @Test
    void v17KeepsLegacyUnknownNonReplayableAndPreservesTerminalReceipts() throws Exception {
        try (Schema schema = new Schema()) {
            schema.migrateTo("16");
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                s.executeUpdate("""
                        INSERT INTO a1_auth_receipts
                          (environment, request_key, request_id, command, state, result_code,
                           original_http_status, created_at)
                        VALUES
                          ('migtest','legacy-unknown','00000000000000000000000001','register',
                           'UNKNOWN',NULL,NULL,UTC_TIMESTAMP(6)),
                          ('migtest','legacy-committed','00000000000000000000000002','register',
                           'CREATED','CREATED',201,UTC_TIMESTAMP(6))
                        """);
            }
            schema.migrateHead();
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                assertThat(count(s, """
                        SELECT COUNT(*) FROM a1_auth_receipts WHERE request_key='legacy-unknown'
                        AND state='UNKNOWN' AND atomic_work=FALSE AND original_http_status IS NULL
                        """)).isEqualTo(1);
                assertThat(count(s, """
                        SELECT COUNT(*) FROM a1_auth_receipts WHERE request_key='legacy-committed'
                        AND state='CREATED' AND atomic_work=FALSE AND original_http_status=201
                        """)).isEqualTo(1);
            }
        }
    }

    @Test
    void v18RetainsUnmappedCursorsAndBackfillsOnlyCorroboratedInboxScope() throws Exception {
        try (Schema schema = new Schema()) {
            schema.migrateTo("17");
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                s.executeUpdate("""
                        INSERT INTO a1_outbox (event_key,environment,aggregate_type,aggregate_id,aggregate_version,
                                               event_type,payload,created_at)
                        VALUES ('00000000000000000000000001','first','SESSION','00000000000000000000000100',
                                1,'SESSION_CREATED','{}',UTC_TIMESTAMP(6)),
                               ('00000000000000000000000002','second','SESSION','00000000000000000000000100',
                                2,'SESSION_REVOKED','{}',UTC_TIMESTAMP(6))
                        """);
                s.executeUpdate("""
                        INSERT INTO a1_inbox (consumer,event_key,payload_digest,processed_at)
                        VALUES ('local-projection','00000000000000000000000001',SHA2('{}',256),UTC_TIMESTAMP(6)),
                               ('local-projection','00000000000000000000000003',SHA2('{}',256),UTC_TIMESTAMP(6))
                        """);
                s.executeUpdate("""
                        INSERT INTO a1_projection_state
                          (consumer,aggregate_type,aggregate_id,applied_version,updated_at)
                        VALUES ('local-projection','SESSION','00000000000000000000000100',2,UTC_TIMESTAMP(6))
                        """);
            }

            List<String> migration = statements(resource("db/migration-a1/V18__a1_scoped_event_projection.sql"));
            // Resume after creating the lock and changing the first inbox table.
            int firstAlter = executeBoundaries(migration).get(1);
            schema.applyPrefix(migration.subList(0, firstAlter));
            schema.migrateHead();

            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                assertThat(count(s, """
                        SELECT COUNT(*) FROM a1_inbox WHERE environment='first' AND outcome='LEGACY'
                        AND event_key='00000000000000000000000001'
                        """)).isEqualTo(1);
                assertThat(count(s, """
                        SELECT COUNT(*) FROM a1_inbox WHERE environment='' AND outcome='LEGACY'
                        AND event_key='00000000000000000000000003'
                        """)).isEqualTo(1);
                assertThat(count(s, """
                        SELECT COUNT(*) FROM a1_projection_state WHERE environment='' AND applied_version=2
                        AND aggregate_id='00000000000000000000000100'
                        """)).isEqualTo(1);
                assertThat(count(s, "SELECT COUNT(*) FROM a1_projection_state WHERE environment<>''")).isZero();
            }
        }
    }

    @Test
    void v19ResumesAfterCreatingPreferencesAndPreservesHistoricalTaskDates() throws Exception {
        try (Schema schema = new Schema()) {
            schema.migrateTo("18");
            schema.seedPlanOwnerData();
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                s.executeUpdate("""
                        INSERT INTO plan_tasks (environment, id, user_id, goal_id, subject, title, due_date,
                                                planned_minutes, spent_seconds, state, created_at, completed_at)
                        SELECT environment, '00000000000000000000000019', user_id, id, 'math', 'existing',
                               '2026-12-03', 30, 40, 'DONE', '2026-12-01', '2026-12-05 16:01:00'
                        FROM plan_goals WHERE environment = 'migtest' AND user_id = 1
                        """);
            }
            schema.applyPrefix(List.of(statements(resource("db/migration-a1/V19__plan_reporting_timezone.sql")).getFirst()));
            schema.migrateHead();
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                assertThat(count(s, """
                        SELECT COUNT(*) FROM plan_tasks WHERE title='existing' AND due_date='2026-12-03'
                        AND completed_at='2026-12-05 16:01:00' AND spent_seconds=40
                        """)).isEqualTo(1);
                assertThat(count(s, "SELECT COUNT(*) FROM plan_reporting_preferences")).isZero();
                assertThat(count(s, """
                        SELECT COUNT(*) FROM information_schema.statistics
                        WHERE table_schema=DATABASE() AND table_name='plan_tasks'
                        AND index_name='idx_task_completion_time' AND column_name='completed_at'
                        """)).isEqualTo(1);
            }
        }
    }

    @Test
    void v20PreservesCommittedLegacyReceiptsAndKeepsPendingResourceFree() throws Exception {
        try (Schema schema = new Schema()) {
            schema.migrateTo("19");
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                s.executeUpdate("""
                        INSERT INTO plan_receipts (environment, user_id, request_key, command, result_id, created_at)
                        VALUES ('migtest',1,'original-task-key','task.complete','00000000000000000000000020',UTC_TIMESTAMP(6))
                        """);
            }
            schema.migrateHead();
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                assertThat(count(s, """
                        SELECT COUNT(*) FROM plan_receipts WHERE request_key='original-task-key'
                        AND operation_state='COMMITTED' AND request_hash IS NULL AND rejection_code IS NULL
                        """)).isEqualTo(1);
                s.executeUpdate("""
                        INSERT INTO plan_receipts (environment, user_id, request_key, command, request_hash,
                                                   result_id, created_at, operation_state)
                        VALUES ('migtest',1,'pending-task-key','task.complete',SHA2('original body',256),
                                '00000000000000000000000020',UTC_TIMESTAMP(6),'UNKNOWN')
                        """);
                assertThat(count(s, """
                        SELECT COUNT(*) FROM plan_receipts WHERE request_key='pending-task-key'
                        AND operation_state='UNKNOWN' AND resource_id IS NULL
                        """)).isEqualTo(1);
            }
        }
    }

    @Test
    void v21ResumesAfterFirstColumnAndNeverAssignsALegacyReceiptToABrowser() throws Exception {
        try (Schema schema = new Schema()) {
            schema.migrateTo("20");
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                s.executeUpdate("""
                        INSERT INTO a1_auth_receipts
                          (environment, request_key, request_id, command, state, result_code,
                           original_http_status, created_at)
                        VALUES ('migtest','legacy-register-key','00000000000000000000000021','register',
                                'CREATED','CREATED',201,UTC_TIMESTAMP(6))
                        """);
            }
            List<String> migration = statements(resource("db/migration-a1/V21__a1_auth_receipt_flow_scope.sql"));
            schema.applyPrefix(migration.subList(0, executeBoundaries(migration).getFirst()));
            schema.migrateHead();
            try (Connection connection = schema.connect(); Statement s = connection.createStatement()) {
                assertThat(count(s, """
                        SELECT COUNT(*) FROM a1_auth_receipts WHERE request_key='legacy-register-key'
                        AND state='CREATED' AND original_http_status=201 AND auth_flow_digest IS NULL
                        """)).isEqualTo(1);
                assertThat(count(s, """
                        SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE()
                        AND column_name='auth_flow_digest'
                        """)).isEqualTo(4);
                assertThat(count(s, "SELECT COUNT(*) FROM a1_auth_flows")).isZero();
            }
        }
    }

    // --------------------------------------------------------------- schema

    private static final class Schema implements AutoCloseable {
        final Env env = env();
        final String name = PREFIX + UUID.randomUUID().toString().substring(0, 8);

        Schema() throws Exception {
            try (Connection c = DriverManager.getConnection(env.baseUrl, env.user, env.password);
                 Statement s = c.createStatement()) {
                try {
                    s.execute("CREATE DATABASE `" + name + "`");
                } catch (Exception refused) {
                    assumeTrue(false, "no CREATE privilege for migration schema: " + refused.getMessage());
                }
            }
        }

        String url() {
            return env.baseUrl.replaceFirst("^(jdbc:mysql://[^/]+/)[^?]+", "$1" + name);
        }

        Connection connect() throws Exception {
            return DriverManager.getConnection(url(), env.user, env.password);
        }

        void migrateTo(String version) {
            Flyway.configure().dataSource(url(), env.user, env.password)
                    .locations("classpath:db/migration", "classpath:db/migration-a1")
                    .target(MigrationVersion.fromVersion(version)).load().migrate();
        }

        void migrateHead() {
            Flyway.configure().dataSource(url(), env.user, env.password)
                    .locations("classpath:db/migration", "classpath:db/migration-a1")
                    .load().migrate();
        }

        void applyPrefix(List<String> prefix) throws Exception {
            try (Connection c = connect(); Statement s = c.createStatement()) {
                for (String sql : prefix) s.execute(sql);
            }
        }

        void seedUsersAndIdentity() throws Exception {
            LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
            try (Connection c = connect(); Statement s = c.createStatement()) {
                s.execute("INSERT INTO a1_users (id, environment, public_id, status, created_at)"
                        + " VALUES (1,'migtest','" + Ulid.next() + "','ACTIVE','" + now + "')");
                s.execute("INSERT INTO a1_login_identities (id, environment, provider, key_digest,"
                        + " user_id, email_display, verified_at, created_at)"
                        + " VALUES (1,'migtest','EMAIL','" + repeat('a', 64)
                        + "',1,'a@example.com','" + now + "','" + now + "')");
            }
        }

        void seedSecondIdentity() throws Exception {
            LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
            try (Connection c = connect(); Statement s = c.createStatement()) {
                s.execute("INSERT INTO a1_users (id, environment, public_id, status, created_at)"
                        + " VALUES (2,'migtest','" + Ulid.next() + "','ACTIVE','" + now + "')");
                s.execute("INSERT INTO a1_login_identities (id, environment, provider, key_digest,"
                        + " user_id, email_display, verified_at, created_at)"
                        + " VALUES (2,'migtest','EMAIL','" + repeat('b', 64)
                        + "',2,'b@example.com','" + now + "','" + now + "')");
            }
        }

        void seedSession() throws Exception {
            LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
            try (Connection c = connect(); Statement s = c.createStatement()) {
                s.execute("INSERT INTO a1_auth_sessions (environment, id, user_id, identity_id,"
                        + " secret_digest, strength, state, version, idle_expires_at,"
                        + " absolute_expires_at, created_at)"
                        + " VALUES ('migtest','" + Ulid.next() + "',1,1,'" + repeat('c', 64)
                        + "','OTP','ACTIVE',0,'" + now.plusHours(2) + "','" + now.plusDays(1)
                        + "','" + now + "')");
            }
        }

        void seedMismatchedSession() throws Exception {
            LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
            try (Connection c = connect(); Statement s = c.createStatement()) {
                // user 1 + identity 2: the old independent FKs allowed this.
                s.execute("INSERT INTO a1_auth_sessions (environment, id, user_id, identity_id,"
                        + " secret_digest, strength, state, version, idle_expires_at,"
                        + " absolute_expires_at, created_at)"
                        + " VALUES ('migtest','" + Ulid.next() + "',1,2,'" + repeat('e', 64)
                        + "','OTP','ACTIVE',0,'" + now.plusHours(2) + "','" + now.plusDays(1)
                        + "','" + now + "')");
            }
        }

        void seedPlanOwnerData() throws Exception {
            LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
            seedUsersAndIdentity();
            try (Connection c = connect(); Statement s = c.createStatement()) {
                s.execute("INSERT INTO plan_goals (environment,id,user_id,title,exam_name,exam_year,"
                        + " weekly_hours,status,created_at,updated_at)"
                        + " VALUES ('migtest','" + Ulid.next() + "',1,'g','exam',2027,10,'ACTIVE','"
                        + now + "','" + now + "')");
            }
        }

        void seedCrossOwnerTask() throws Exception {
            LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
            seedSecondIdentity();
            try (Connection c = connect(); Statement s = c.createStatement()) {
                String goalId;
                try (ResultSet rs = s.executeQuery(
                        "SELECT id FROM plan_goals WHERE environment='migtest'")) {
                    assertThat(rs.next()).isTrue();
                    goalId = rs.getString(1);
                }
                // user 2's task points at user 1's goal.
                s.execute("INSERT INTO plan_tasks (environment,id,user_id,goal_id,subject,title,"
                        + " due_date,planned_minutes,spent_seconds,state,created_at)"
                        + " VALUES ('migtest','" + Ulid.next() + "',2,'" + goalId
                        + "','数学','cross-owner','2026-12-05',30,0,'TODO','" + now + "')");
            }
        }

        void assertV15FinalState() throws Exception {
            try (Connection c = connect(); Statement s = c.createStatement()) {
                assertThat(count(s, "SELECT COUNT(*) FROM information_schema.table_constraints"
                        + " WHERE table_schema=DATABASE() AND table_name='a1_auth_sessions'"
                        + " AND constraint_name='fk_session_identity_user' AND constraint_type='FOREIGN KEY'"))
                        .as("composite session FK exists").isEqualTo(1);
                assertThat(count(s, "SELECT COUNT(*) FROM information_schema.table_constraints"
                        + " WHERE table_schema=DATABASE() AND table_name='a1_auth_sessions'"
                        + " AND constraint_name='fk_session_identity' AND constraint_type='FOREIGN KEY'"))
                        .as("old identity-only session FK removed").isZero();
                assertThat(count(s, "SELECT COUNT(*) FROM a1_auth_sessions WHERE environment='migtest'"))
                        .as("session row preserved").isEqualTo(1);
                // The composite FK rejects a mismatched write at the DB level.
                boolean rejected = false;
                try {
                    s.execute("INSERT INTO a1_auth_sessions (environment, id, user_id, identity_id,"
                            + " secret_digest, strength, state, version, idle_expires_at,"
                            + " absolute_expires_at, created_at)"
                            + " VALUES ('migtest','" + Ulid.next() + "',1,999,'" + repeat('9', 64)
                            + "','OTP','ACTIVE',0,NOW(),NOW(),NOW())");
                } catch (Exception expected) {
                    rejected = true;
                }
                assertThat(rejected).as("mismatched identity is rejected by the composite FK").isTrue();
            }
        }

        void assertV16FinalState() throws Exception {
            try (Connection c = connect(); Statement s = c.createStatement()) {
                assertThat(count(s, "SELECT COUNT(*) FROM information_schema.columns"
                        + " WHERE table_schema=DATABASE() AND table_name='plan_receipts'"
                        + " AND column_name IN ('request_hash','resource_id')"))
                        .as("receipt binding columns exist").isEqualTo(2);
                assertThat(count(s, "SELECT COUNT(*) FROM information_schema.tables"
                        + " WHERE table_schema=DATABASE() AND table_name='plan_focus_segments'"))
                        .as("focus segment authority table exists").isEqualTo(1);
                assertThat(count(s, "SELECT COUNT(*) FROM information_schema.table_constraints"
                        + " WHERE table_schema=DATABASE() AND table_name='plan_tasks'"
                        + " AND constraint_name='fk_task_goal_user' AND constraint_type='FOREIGN KEY'"))
                        .as("composite task/goal owner FK exists").isEqualTo(1);
                assertThat(count(s, "SELECT COUNT(*) FROM information_schema.table_constraints"
                        + " WHERE table_schema=DATABASE() AND table_name='plan_tasks'"
                        + " AND constraint_name='fk_task_goal' AND constraint_type='FOREIGN KEY'"))
                        .as("old goal-only FK removed").isZero();
                assertThat(count(s, "SELECT COUNT(*) FROM flyway_schema_history"
                        + " WHERE success=1 AND version IN ('15','16')")).isEqualTo(2);
            }
        }

        @Override
        public void close() throws Exception {
            try (Connection c = DriverManager.getConnection(env.baseUrl, env.user, env.password);
                 Statement s = c.createStatement()) {
                s.execute("DROP DATABASE IF EXISTS `" + name + "`");
            }
        }
    }

    // --------------------------------------------------------------- helpers

    private record Env(String baseUrl, String user, String password) {
    }

    private static Env env() {
        String url = System.getenv("STUDYWEAVE_DB_URL");
        String user = System.getenv("STUDYWEAVE_DB_USER");
        String password = System.getenv("STUDYWEAVE_DB_PASSWORD");
        assumeTrue(url != null && user != null && password != null, "DB env required");
        return new Env(url, user, password);
    }

    private static List<Integer> executeBoundaries(List<String> statements) {
        List<Integer> boundaries = new ArrayList<>();
        for (int i = 2; i < statements.size(); i++) {
            // Each guarded block is SET @ddl = (... 'ALTER/CREATE ...'); then
            // PREPARE; EXECUTE; DEALLOCATE. The EXECUTE follows the SET by 2.
            String set = statements.get(i - 2);
            String execute = statements.get(i);
            if (execute.startsWith("EXECUTE")
                    && (set.contains("'ALTER TABLE") || set.contains("'CREATE TABLE"))) {
                boundaries.add(i + 1); // subList end right after this EXECUTE
            }
        }
        return boundaries;
    }

    private static List<Integer> withEdges(List<Integer> boundaries, int total) {
        List<Integer> all = new ArrayList<>();
        all.add(0);
        all.addAll(boundaries);
        if (all.get(all.size() - 1) != total) all.add(total);
        return all;
    }

    private static String resource(String path) throws Exception {
        try (var in = A1PlanOwnershipMigrationTest.class.getClassLoader().getResourceAsStream(path)) {
            assertThat(in).as(path).isNotNull();
            return new String(in.readAllBytes(), StandardCharsets.UTF_8);
        }
    }

    private static List<String> statements(String sql) {
        StringBuilder noComments = new StringBuilder();
        for (String line : sql.split("\n", -1)) {
            if (line.trim().startsWith("--")) continue;
            noComments.append(line).append('\n');
        }
        List<String> out = new ArrayList<>();
        for (String chunk : noComments.toString().split(";")) {
            String trimmed = chunk.trim();
            if (!trimmed.isEmpty()) out.add(trimmed);
        }
        return out;
    }

    private static int count(Statement s, String sql) throws Exception {
        try (ResultSet rs = s.executeQuery(sql)) {
            assertThat(rs.next()).isTrue();
            return rs.getInt(1);
        }
    }

    private static String repeat(char c, int n) {
        return String.valueOf(c).repeat(n);
    }
}

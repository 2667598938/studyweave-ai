package com.studyweave.a1;

import com.studyweave.a0.StudyweaveA0Application;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

@SpringBootTest(classes = StudyweaveA0Application.class, properties = {
        "studyweave.a1.enabled=true",
        "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1"})
class A1OutboxProjectionIntegrationTest {
    private static final String TYPE = "TEST_PROJECTION";
    private static final long WAIT_SECONDS = 10;

    @Autowired
    private JdbcTemplate jdbc;
    @Autowired
    private PlatformTransactionManager transactions;
    @Autowired
    private SimulatedEmailSender mail;
    @Autowired
    private CsrfService csrf;

    @Test
    void twoConnectionsClassifySameVersionOnceAndRollbackRetainsNoInboxEvidence() throws Exception {
        String environment = scope();
        String aggregate = Ulid.next();
        String firstKey = event(environment, TYPE, aggregate, 1, "FIRST");
        String duplicateVersion = event(environment, TYPE, aggregate, 1, "OTHER_EVENT");
        OutboxRelay worker = new OutboxRelay(jdbc, environment);
        TransactionTemplate tx = new TransactionTemplate(transactions);
        tx.executeWithoutResult(status -> {
            assertThat(worker.drain(1).projected()).isEqualTo(1);
            status.setRollbackOnly();
        });
        assertThat(version(environment, TYPE, aggregate)).isNull();
        assertThat(inbox(environment, firstKey)).isNull();

        CountDownLatch firstApplied = new CountDownLatch(1);
        CountDownLatch allowCommit = new CountDownLatch(1);
        CountDownLatch secondConnected = new CountDownLatch(1);
        try (var pool = Executors.newFixedThreadPool(2)) {
            var first = pool.submit(() -> tx.execute(status -> {
                Long connection = jdbc.queryForObject("SELECT CONNECTION_ID()", Long.class);
                assertThat(worker.drain(1).projected()).isEqualTo(1);
                firstApplied.countDown();
                await(allowCommit);
                return connection;
            }));

            try {
                await(firstApplied);
                var second = pool.submit(() -> tx.execute(status -> {
                    Long connection = jdbc.queryForObject("SELECT CONNECTION_ID()", Long.class);
                    secondConnected.countDown();
                    OutboxRelay.Result result = worker.drain(1);
                    assertThat(result.old()).isEqualTo(1);
                    assertThat(result.projected()).isZero();
                    return connection;
                }));
                await(secondConnected);
                assertThatThrownBy(() -> second.get(200, TimeUnit.MILLISECONDS))
                        .isInstanceOf(TimeoutException.class);
                assertThat(version(environment, TYPE, aggregate)).isNull();
                allowCommit.countDown();
                assertThat(first.get(WAIT_SECONDS, TimeUnit.SECONDS))
                        .isNotEqualTo(second.get(WAIT_SECONDS, TimeUnit.SECONDS));
            } finally {
                allowCommit.countDown();
            }
        }
        assertThat(version(environment, TYPE, aggregate)).isEqualTo(BigInteger.ONE);
        assertThat(inbox(environment, firstKey)).isEqualTo("APPLIED");
        assertThat(inbox(environment, duplicateVersion)).isEqualTo("OLD");
    }

    @Test
    void sameEventAndAggregateKeysAreIndependentAcrossEnvironments() {
        String left = scope();
        String right = scope();
        String aggregate = Ulid.next();
        String eventKey = Ulid.next();
        insertEvent(left, TYPE, aggregate, eventKey, BigInteger.ONE, "FIRST", "{\"scope\":1}");
        insertEvent(right, TYPE, aggregate, eventKey, BigInteger.TWO, "GAPPED", "{\"scope\":2}");

        assertThat(drain(left, 10).projected()).isEqualTo(1);
        assertThat(drain(right, 10).gap()).isEqualTo(1);
        assertThat(version(right, TYPE, aggregate)).isNull();
        assertThat(inbox(right, eventKey)).isNull();
        jdbc.update("UPDATE a1_outbox SET payload = '{\"scope\":3}' WHERE environment = ? AND event_key = ?",
                left, eventKey);
        TransactionTemplate tx = new TransactionTemplate(transactions);
        int leftConflicts = tx.execute(status -> new OutboxRelay(jdbc, left).auditConflicts());
        int rightConflicts = tx.execute(status -> new OutboxRelay(jdbc, right).auditConflicts());
        assertThat(leftConflicts).isEqualTo(1);
        assertThat(rightConflicts).isZero();

        event(right, TYPE, aggregate, 1, "FIRST");
        assertThat(drain(right, 10).projected()).isEqualTo(1);
        assertThat(drain(right, 10).projected()).isEqualTo(1);
        assertThat(version(left, TYPE, aggregate)).isEqualTo(BigInteger.ONE);
        assertThat(version(right, TYPE, aggregate)).isEqualTo(BigInteger.TWO);
        assertThat(gapResolution(right, eventKey)).isEqualTo("CONTIGUOUS");
    }

    @Test
    void gapsDoNotStarveFreshWorkAndResumeWhenTheMissingEventAppears() {
        String environment = scope();
        String pendingAggregate = Ulid.next();
        String later = event(environment, TYPE, pendingAggregate, 2, "LATER");
        for (int i = 0; i < 8; i++) {
            event(environment, TYPE, Ulid.next(), 12, "GAPPED");
        }
        String available = Ulid.next();
        event(environment, TYPE, available, 1, "READY");
        for (int round = 0; round < 3; round++) {
            assertThat(drain(environment, 3).gap()).isEqualTo(3);
        }
        assertThat(drain(environment, 3).projected()).isEqualTo(1);
        assertThat(version(environment, TYPE, available)).isEqualTo(BigInteger.ONE);

        event(environment, TYPE, pendingAggregate, 1, "FIRST");
        assertThat(drain(environment, 3).projected()).isEqualTo(1);
        assertThat(drain(environment, 3).projected()).isEqualTo(1);
        assertThat(gapResolution(environment, later)).isEqualTo("CONTIGUOUS");
        assertThat(drain(environment, 3).total()).isZero();
    }

    @Test
    void exactUnsignedVersionsCrossTheSignedBoundaryAndStopAtU64Max() {
        String environment = scope();
        String atSignedBoundary = Ulid.next();
        String atUnsignedMax = Ulid.next();
        BigInteger signedBoundary = BigInteger.ONE.shiftLeft(63);
        BigInteger max = BigInteger.ONE.shiftLeft(64).subtract(BigInteger.ONE);

        seedCursor(environment, atSignedBoundary, signedBoundary.subtract(BigInteger.ONE));
        insertEvent(environment, TYPE, atSignedBoundary, Ulid.next(), signedBoundary, "BOUNDARY", "{}");
        String pendingMax = Ulid.next();
        insertEvent(environment, TYPE, atUnsignedMax, pendingMax, max, "MAX", "{}");
        assertThat(drain(environment, 10)).isEqualTo(new OutboxRelay.Result(1, 0, 1, 0));
        assertThat(version(environment, TYPE, atSignedBoundary)).isEqualTo(signedBoundary);
        seedCursor(environment, atUnsignedMax, max.subtract(BigInteger.ONE));
        assertThat(drain(environment, 10).projected()).isEqualTo(1);
        assertThat(gapResolution(environment, pendingMax)).isEqualTo("CONTIGUOUS");
        insertEvent(environment, TYPE, atUnsignedMax, Ulid.next(), max, "ALREADY_AT_MAX", "{}");
        assertThat(drain(environment, 10).old()).isEqualTo(1);
        assertThat(version(environment, TYPE, atUnsignedMax)).isEqualTo(max);
        assertThatThrownBy(() -> insertEvent(environment, TYPE, atUnsignedMax, Ulid.next(),
                max.add(BigInteger.ONE), "OUTSIDE_U64", "{}")).isInstanceOf(DataAccessException.class);
    }

    @Test
    void missingSessionEventRecoversFromTheActualRevokedSession() {
        String environment = scope();
        String email = "projection-" + Ulid.next() + "@example.com";
        AuthService auth = new AuthService(jdbc, mail, csrf, transactions, environment, null, 0);
        AuthFlowService.Flow flow = new AuthFlowService(jdbc, environment).issue();
        auth.register(flow, new A1Dtos.RegisterRequest(proof(auth, flow, email), Ulid.next(), Ulid.next(), true, Ulid.next()));
        AuthService.LoginOutcome login = auth.login(flow,
                new A1Dtos.LoginRequest(proof(auth, flow, email), false, Ulid.next()));
        String session = login.body().sessions().getFirst().sessionId();
        auth.logout(flow, login.cookieSecret(), new A1Dtos.LogoutRequest(Ulid.next()));
        assertThat(jdbc.update("""
                DELETE FROM a1_outbox WHERE environment = ? AND aggregate_id = ? AND event_type = 'SESSION_CREATED'
                """, environment, session)).isEqualTo(1);
        String revocation = jdbc.queryForObject("""
                SELECT event_key FROM a1_outbox WHERE environment = ? AND aggregate_id = ? AND event_type = 'SESSION_REVOKED'
                """, String.class, environment, session);

        assertThat(drain(environment, 10).projected()).isEqualTo(2);
        assertThat(version(environment, "SESSION", session)).isEqualTo(BigInteger.TWO);
        assertThat(gapResolution(environment, revocation)).isEqualTo("AUTHORITY_SNAPSHOT");
        assertThat(jdbc.queryForObject("""
                SELECT snapshot_state FROM a1_projection_state WHERE environment = ? AND aggregate_id = ?
                """, String.class, environment, session)).isEqualTo("REVOKED");
        event(environment, "SESSION", session, 1, "SESSION_CREATED");
        assertThat(drain(environment, 10).old()).isEqualTo(1);
        assertThat(version(environment, "SESSION", session)).isEqualTo(BigInteger.TWO);
        assertThatThrownBy(() -> auth.session(login.cookieSecret()))
                .isInstanceOfSatisfying(A1Exception.class, error -> assertThat(error.httpStatus()).isEqualTo(401));
    }

    private String proof(AuthService auth, AuthFlowService.Flow flow, String email) {
        var issued = auth.issue(flow, new A1Dtos.IssueRequest(email, "IDENTITY_DISCOVERY", Ulid.next()));
        return auth.verify(flow, issued.challengeId(), new A1Dtos.VerifyRequest(mail.latest(email).code(), Ulid.next())).proofRef();
    }

    private String event(String environment, String type, String aggregate, long version, String kind) {
        String key = Ulid.next();
        insertEvent(environment, type, aggregate, key, BigInteger.valueOf(version), kind, "{}");
        return key;
    }

    private void insertEvent(String environment, String type, String aggregate, String key,
                             BigInteger version, String kind, String payload) {
        jdbc.update("""
                INSERT INTO a1_outbox (environment, event_key, aggregate_type, aggregate_id, aggregate_version,
                                       event_type, payload, created_at)
                VALUES (?,?,?,?,?,?,?,UTC_TIMESTAMP(6))
                """, environment, key, type, aggregate, new BigDecimal(version), kind, payload);
    }

    private void seedCursor(String environment, String aggregate, BigInteger version) {
        jdbc.update("""
                INSERT INTO a1_projection_state (environment, consumer, aggregate_type, aggregate_id,
                                                applied_version, updated_at, applied_source)
                VALUES (?,?,?,?,?,UTC_TIMESTAMP(6),'EVENT')
                """, environment, OutboxRelay.CONSUMER, TYPE, aggregate, new BigDecimal(version));
    }

    private BigInteger version(String environment, String type, String aggregate) {
        return jdbc.query("""
                SELECT applied_version FROM a1_projection_state
                WHERE environment = ? AND consumer = ? AND aggregate_type = ? AND aggregate_id = ?
                """, (row, number) -> new BigInteger(row.getString(1)), environment, OutboxRelay.CONSUMER,
                type, aggregate).stream().findFirst().orElse(null);
    }

    private String inbox(String environment, String eventKey) {
        return jdbc.queryForList("SELECT outcome FROM a1_inbox WHERE environment=? AND consumer=? AND event_key=?",
                String.class, environment, OutboxRelay.CONSUMER, eventKey).stream().findFirst().orElse(null);
    }

    private String gapResolution(String environment, String eventKey) {
        return jdbc.queryForObject("""
                SELECT resolution FROM a1_projection_gap WHERE environment=? AND consumer=? AND event_key=?
                """, String.class, environment, OutboxRelay.CONSUMER, eventKey);
    }

    private OutboxRelay.Result drain(String environment, int limit) {
        return new TransactionTemplate(transactions).execute(status -> new OutboxRelay(jdbc, environment).drain(limit));
    }

    private static String scope() {
        return "ev-" + Ulid.next();
    }

    private static void await(CountDownLatch latch) {
        try {
            if (!latch.await(WAIT_SECONDS, TimeUnit.SECONDS)) throw new IllegalStateException("latch expired");
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(interrupted);
        }
    }
}

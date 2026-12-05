package com.studyweave.a1;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.Cookie;
import org.junit.jupiter.api.MethodOrderer;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestMethodOrder;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DataSourceUtils;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;

import java.sql.SQLException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * End-to-end AUTH-A1 flow against the real isolated MySQL.
 *
 * This is the only place the simulated OTP can be read, because
 * {@link SimulatedEmailSender} keeps codes in memory and no HTTP endpoint
 * exposes them (exposing one would be a production backdoor).
 *
 * Each assertion names the A1R9 row it speaks to. The test produces evidence;
 * it does not flip any acceptance row to PASS by itself.
 */
@SpringBootTest(classes = com.studyweave.a0.StudyweaveA0Application.class,
        properties = {
                "studyweave.a1.enabled=true",
                "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1",
                "studyweave.a1.resend-delay-seconds=0"
        })
@AutoConfigureMockMvc
@org.springframework.context.annotation.Import(AuthBrowserTestConfiguration.class)
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class A1FlowIntegrationTest {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private ObjectMapper json;

    @Autowired
    private SimulatedEmailSender mail;

    @Autowired
    private OutboxRelay relay;

    @Autowired
    private JdbcTemplate jdbc;

    @Autowired
    private AuthService auth;
    @Autowired
    private AuthBrowserTestConfiguration.Browser browser;

    @Autowired
    private AuthFlowService authFlows;

    @Autowired
    private CsrfService csrfService;

    @Autowired
    private PlatformTransactionManager transactions;

    private static final String EMAIL =
            "it-" + UUID.randomUUID().toString().substring(0, 12) + "@example.com";

    /** A fresh single-use CSRF token, exactly as a browser would obtain it. */
    private String csrf() throws Exception {
        MvcResult boot = mvc.perform(get("/auth/bootstrap")).andReturn();
        return body(boot).get("csrf_token").asText();
    }

    private static String requestKey() {
        return UUID.randomUUID().toString().replace("-", "");
    }

    private JsonNode body(MvcResult result) throws Exception {
        return json.readTree(result.getResponse().getContentAsString());
    }

    private int status(MvcResult result) {
        return result.getResponse().getStatus();
    }

    private JsonNode postJson(String path, Map<String, Object> payload) throws Exception {
        return body(mvc.perform(post(path)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(payload)))
                .andReturn());
    }

    @Test
    @Order(1)
    void fullLifecycle() throws Exception {
        // ---------- bootstrap ----------
        MvcResult bootstrap = mvc.perform(get("/auth/bootstrap")).andReturn();
        assertThat(status(bootstrap)).isEqualTo(200);
        JsonNode boot = body(bootstrap);
        assertThat(boot.get("request_id").asText()).matches("^[0-7][0-9A-HJKMNP-TV-Z]{25}$");
        assertThat(boot.get("registration_mode").asText()).isEqualTo("OPEN");
        String terms = boot.get("terms_version").asText();
        String privacy = boot.get("privacy_notice_version").asText();

        // ---------- issue: identical shape regardless of account existence (A1R9-09) ----------
        String challengeId = issueChallenge();
        SimulatedEmailSender.Delivery delivery = mail.latest(EMAIL);
        assertThat(delivery).isNotNull();
        assertThat(delivery.code()).matches("[0-9]{6}");

        // ---------- wrong code -> 401 INVALID_CODE, challenge stays usable ----------
        MvcResult bad = mvc.perform(post("/auth/email/challenges/" + challengeId + "/verify")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(
                                Map.of("code", "000000", "request_key", requestKey()))))
                .andReturn();
        assertThat(status(bad))
                .as("challengeId=%s code=%s body=%s", challengeId, delivery.code(),
                        bad.getResponse().getContentAsString())
                .isEqualTo(401);
        assertThat(body(bad).get("code").asText()).isEqualTo("INVALID_CODE");

        // ---------- correct code -> CONFIRM_CREATE_OR_BIND ----------
        String proofForRegister = verify(challengeId, delivery.code(), "CONFIRM_CREATE_OR_BIND");

        // ---------- register -> 201 CREATED / NOT_CREATED (A1R9-06) ----------
        MvcResult register = register(proofForRegister, terms, privacy);
        assertThat(status(register)).isEqualTo(201);
        JsonNode registerBody = body(register);
        assertThat(registerBody.get("account_state").asText()).isEqualTo("CREATED");
        assertThat(registerBody.get("session_state").asText()).isEqualTo("NOT_CREATED");
        String userId = registerBody.get("user_id").asText();
        assertThat(userId).matches("^[0-7][0-9A-HJKMNP-TV-Z]{25}$");

        // ---------- the same proof cannot create a second account ----------
        MvcResult reused = register(proofForRegister, terms, privacy);
        assertThat(status(reused)).isEqualTo(401);
        assertThat(body(reused).get("code").asText()).isEqualTo("PROOF_CONSUMED");

        // ---------- second challenge now resolves to LOGIN ----------
        String challenge2 = issueChallenge();
        SimulatedEmailSender.Delivery delivery2 = mail.latest(EMAIL);
        String proofForLogin = verify(challenge2, delivery2.code(), "LOGIN");

        // ---------- login -> 200 SESSION_CREATED + HttpOnly cookie ----------
        String loginKey = requestKey();
        MvcResult login = mvc.perform(post("/auth/login")
                        .header("X-CSRF-Token", csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "proof_ref", proofForLogin,
                                "keep_signed_in", false,
                                "request_key", loginKey))))
                .andReturn();
        assertThat(status(login)).isEqualTo(200);
        assertThat(body(login).get("state").asText()).isEqualTo("SESSION_CREATED");

        MockHttpServletResponse loginResponse = login.getResponse();
        String setCookie = loginResponse.getHeader("Set-Cookie");
        assertThat(setCookie).isNotNull();
        assertThat(setCookie).contains("HttpOnly");
        String cookieValue = extractCookie(setCookie);

        // ---------- session readable only via the cookie (A1R9-11) ----------
        MvcResult session = mvc.perform(get("/auth/session")
                        .cookie(new Cookie("sw_a1_session", cookieValue)))
                .andReturn();
        assertThat(status(session)).isEqualTo(200);
        JsonNode sessionBody = body(session);
        assertThat(sessionBody.get("user_id").asText()).isEqualTo(userId);
        assertThat(sessionBody.get("strength").asText()).isEqualTo("EMAIL_LOW");
        assertThat(sessionBody.get("version").asText()).isEqualTo("0");

        String loginReceiptPath = "/auth/receipts/" + loginKey;
        assertThat(status(mvc.perform(get(loginReceiptPath)).andReturn())).isEqualTo(404);
        assertThat(status(mvc.perform(get(loginReceiptPath).param("command", "register")).andReturn())).isEqualTo(404);
        MvcResult minimalReceipt = mvc.perform(get(loginReceiptPath).param("command", "login")).andReturn();
        assertThat(status(minimalReceipt)).isEqualTo(200);
        assertThat(body(minimalReceipt).get("result_code").asText()).isEqualTo("SESSION_CREATED");
        assertThat(body(minimalReceipt).path("result_ref").isNull()).isTrue();

        Cookie originalSession = new Cookie("sw_a1_session", cookieValue);
        MvcResult matchingReceipt = mvc.perform(get(loginReceiptPath).param("command", "login")
                .cookie(originalSession)).andReturn();
        assertThat(body(matchingReceipt).get("result_ref")).isEqualTo(sessionBody.get("session_id"));
        assertThat(matchingReceipt.getResponse().getHeader("Set-Cookie")).isNull();
        UserIdentity otherUser = insertUserIdentity(sha256Hex("email:receipt-" + requestKey()), "ACTIVE");
        Cookie otherSession = new Cookie("sw_a1_session", insertActiveSession(otherUser));
        assertThat(body(mvc.perform(get(loginReceiptPath).param("command", "login").cookie(otherSession)).andReturn())
                .path("result_ref").isNull()).isTrue();

        // ---------- replayed login key returns the receipt and mints no new secret (A1R9-10) ----------
        MvcResult replayLogin = mvc.perform(post("/auth/login")
                        .header("X-CSRF-Token", csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "proof_ref", proofForLogin,
                                "keep_signed_in", false,
                                "request_key", loginKey))))
                .andReturn();
        assertThat(status(replayLogin)).isEqualTo(409);
        assertThat(body(replayLogin).get("code").asText()).isEqualTo("REAUTH_REQUIRED");
        assertThat(replayLogin.getResponse().getHeader("Set-Cookie")).isNull();

        // ---------- registering an existing identity -> 200 ALREADY_CREATED (A1R9-07) ----------
        String challenge3 = issueChallenge();
        SimulatedEmailSender.Delivery delivery3 = mail.latest(EMAIL);
        String proofForExisting = verify(challenge3, delivery3.code(), "LOGIN");
        MvcResult registerAgain = register(proofForExisting, terms, privacy);
        assertThat(status(registerAgain)).isEqualTo(200);
        JsonNode again = body(registerAgain);
        assertThat(again.get("account_state").asText()).isEqualTo("ALREADY_CREATED");
        assertThat(again.get("session_state").asText()).isEqualTo("REAUTH_REQUIRED");
        assertThat(again.get("user_id").asText()).isEqualTo(userId);

        // ---------- logout -> REVOKED, repeat -> ALREADY_REVOKED ----------
        String logoutKey = requestKey();
        MvcResult logout = mvc.perform(post("/auth/logout")
                        .header("X-CSRF-Token", csrf())
                        .cookie(originalSession)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of("request_key", logoutKey))))
                .andReturn();
        assertThat(status(logout)).isEqualTo(200);
        assertThat(body(logout).get("state").asText()).isEqualTo("REVOKED");

        String receiptPath = "/auth/receipts/" + logoutKey;
        assertThat(status(mvc.perform(get(receiptPath).param("command", "logout")).andReturn())).isEqualTo(404);
        assertThat(status(mvc.perform(get(receiptPath).param("command", "logout").cookie(otherBrowser(), originalSession))
                .andReturn())).isEqualTo(404);
        MvcResult receipt = mvc.perform(get(receiptPath).param("command", "logout").cookie(originalSession)).andReturn();
        assertThat(status(receipt)).isEqualTo(200);
        assertThat(body(receipt).get("state").asText()).isEqualTo("COMMITTED");
        assertThat(body(receipt).get("result_code").asText()).isEqualTo("REVOKED");
        assertThat(body(receipt).path("result_ref").isNull()).isTrue();
        assertThat(receipt.getResponse().getHeader("Set-Cookie")).isNull();

        MvcResult logoutAgain = mvc.perform(post("/auth/logout")
                        .header("X-CSRF-Token", csrf())
                        .cookie(new Cookie("sw_a1_session", cookieValue))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of("request_key", requestKey()))))
                .andReturn();
        assertThat(body(logoutAgain).get("state").asText()).isEqualTo("ALREADY_REVOKED");

        // ---------- revoked session stops working ----------
        MvcResult afterLogout = mvc.perform(get("/auth/session")
                        .cookie(new Cookie("sw_a1_session", cookieValue)))
                .andReturn();
        assertThat(status(afterLogout)).isEqualTo(401);
        assertThat(body(mvc.perform(get(loginReceiptPath).param("command", "login").cookie(originalSession)).andReturn())
                .path("result_ref").isNull()).isTrue();
    }

    @Test
    @Order(4)
    void writeWithoutCsrfIsRejected() throws Exception {
        MvcResult noCsrf = mvc.perform(post("/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "proof_ref", "p1_whatever",
                                "keep_signed_in", false,
                                "request_key", requestKey()))))
                .andReturn();
        assertThat(status(noCsrf)).isEqualTo(403);
        assertThat(body(noCsrf).get("code").asText()).isEqualTo("CSRF_REQUIRED");
    }

    /**
     * A1R9-12: the per-identity bucket must not be oversold under concurrency.
     * Ten simultaneous issues for the same address, cap is 5, so exactly five
     * may be accepted and the rest must be 429. This exercises the conditional
     * UPDATE (used < cap) rather than a read-then-write check.
     */
    @Test
    @Order(5)
    void concurrentIssueRespectsCap() throws Exception {
        String raceEmail = "race-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        int callers = 10;
        ExecutorService pool = Executors.newFixedThreadPool(callers);
        CountDownLatch start = new CountDownLatch(1);
        List<Future<Integer>> futures = new ArrayList<>();

        for (int i = 0; i < callers; i++) {
            futures.add(pool.submit(() -> {
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("email", raceEmail);
                req.put("purpose", "IDENTITY_DISCOVERY");
                req.put("request_key", requestKey());
                start.await();
                MvcResult r = mvc.perform(post("/auth/email/challenges")
                                .contentType(MediaType.APPLICATION_JSON)
                                .content(json.writeValueAsString(req)))
                        .andReturn();
                return r.getResponse().getStatus();
            }));
        }
        start.countDown();

        int accepted = 0;
        int limited = 0;
        for (Future<Integer> f : futures) {
            int status = f.get(30, TimeUnit.SECONDS);
            if (status == 202) {
                accepted++;
            } else if (status == 429) {
                limited++;
            }
        }
        pool.shutdown();

        assertThat(accepted).as("accepted issues must equal the cap of 5").isEqualTo(5);
        assertThat(limited).as("the remaining callers must be rate limited").isEqualTo(5);
    }

    /**
     * A1R9-17: duplicate delivery must not create a second projection row.
     * The relay projects pending events once; a second drain finds nothing new,
     * and the inbox row count equals the number of events actually projected.
     */
    @Test
    @Order(6)
    void inboxDeduplicatesReplays() {
        int before = inboxRows();

        int first = relay.drainOnce(100);
        assertThat(first).as("the lifecycle should have produced at least one event")
                .isGreaterThan(0);

        // Compare the delta, not the global count: the isolated DB keeps rows
        // from earlier runs, so an absolute assertion would be flaky.
        int after = inboxRows();
        assertThat(after - before).as("each projected event adds exactly one row")
                .isEqualTo(first);

        int second = relay.drainOnce(100);
        assertThat(second).as("a second drain must project nothing new").isZero();
        assertThat(inboxRows()).as("a replay must not add rows").isEqualTo(after);
    }

    private int inboxRows() {
        Integer rows = jdbc.queryForObject(
                "SELECT COUNT(*) FROM a1_inbox WHERE consumer = ?",
                Integer.class, OutboxRelay.CONSUMER);
        return rows == null ? 0 : rows;
    }

    /**
     * A1R9-08: a legacy UNKNOWN exposes no outcome and cannot be replayed as
     * an atomic intent without evidence about its original execution.
     */
    @Test
    @Order(7)
    void historicUnboundReceiptIsNotAuthorizedByItsRequestKey() throws Exception {
        String key = "unknown-" + UUID.randomUUID().toString().replace("-", "");
        jdbc.update("""
                INSERT INTO a1_auth_receipts
                  (environment, request_key, request_id, command, state, created_at)
                VALUES (?,?,?,'register','UNKNOWN',?)
                """, "local", key, Ulid.next(),
                java.time.LocalDateTime.now(java.time.ZoneOffset.UTC));

        MvcResult result = mvc.perform(get("/auth/receipts/" + key).param("command", "register")).andReturn();
        assertThat(status(result)).isEqualTo(404);
        assertThat(body(result).get("code").asText()).isEqualTo("RECEIPT_NOT_FOUND");
        A1Dtos.RegisterRequest sameKey = new A1Dtos.RegisterRequest(
                "unused-proof", Ulid.next(), Ulid.next(), true, key);
        assertThatThrownBy(() -> auth.register(browser.flow(), sameKey))
                .isInstanceOfSatisfying(A1Exception.class,
                        error -> assertThat(error.code()).isEqualTo("RECEIPT_NOT_FOUND"));
        assertThat(jdbc.queryForObject("SELECT state FROM a1_auth_receipts WHERE environment='local' AND request_key=?",
                String.class, key)).isEqualTo("UNKNOWN");
    }

    /**
     * A1R9-18/19: the relay must refuse a gapped event instead of applying it,
     * and must not let a stale event roll the projection back.
     */
    @Test
    @Order(8)
    void relayRefusesGapsAndStaleEvents() {
        relay.drainOnce(10_000); // clear pending from earlier tests

        String aggregateId = Ulid.next();
        insertOutbox(aggregateId, 1L);
        assertThat(relay.drain(1000).projected()).isEqualTo(1);
        assertThat(appliedVersion(aggregateId)).isEqualTo(1L);

        // Gap: version 3 arrives while 2 is missing -> must not be applied.
        insertOutbox(aggregateId, 3L);
        OutboxRelay.Result gapped = relay.drain(1000);
        assertThat(gapped.gap()).as("the gapped event is refused, not applied")
                .isGreaterThanOrEqualTo(1);
        assertThat(appliedVersion(aggregateId)).as("gap must not advance state").isEqualTo(1L);

        Integer gapRows = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_projection_gap
                WHERE aggregate_id = ? AND expected_version = 2 AND received_version = 3
                """, Integer.class, aggregateId);
        assertThat(gapRows).isEqualTo(1);

        // Stale: another version 1 for the same aggregate -> OLD, no rollback.
        // A different event_type is used because the unique key
        // (env,type,id,version,event_type) already forbids the identical row.
        insertOutbox(aggregateId, 1L, "TEST_EVENT_REPLAY");
        OutboxRelay.Result stale = relay.drain(1000);
        assertThat(stale.old()).isGreaterThanOrEqualTo(1);
        assertThat(appliedVersion(aggregateId)).as("stale event must not change state")
                .isEqualTo(1L);
    }

    private void insertOutbox(String aggregateId, long version) {
        insertOutbox(aggregateId, version, "TEST_EVENT");
    }

    private void insertOutbox(String aggregateId, long version, String eventType) {
        jdbc.update("""
                INSERT INTO a1_outbox
                  (event_key, environment, aggregate_type, aggregate_id,
                   aggregate_version, event_type, payload, created_at)
                VALUES (?,?,?,?,?,?,?,?)
                """, Ulid.next(), "local", "TEST_AGGREGATE", aggregateId, version,
                eventType, "{\"k\":\"v\"}",
                java.time.LocalDateTime.now(java.time.ZoneOffset.UTC));
    }

    private long appliedVersion(String aggregateId) {
        java.util.List<Long> rows = jdbc.queryForList("""
                SELECT applied_version FROM a1_projection_state
                WHERE consumer = ? AND aggregate_type = 'TEST_AGGREGATE' AND aggregate_id = ?
                """, Long.class, OutboxRelay.CONSUMER, aggregateId);
        return rows.isEmpty() ? 0L : rows.get(0);
    }

    /**
     * Audit C5-A1-01: the failed-attempt counter must survive the rollback caused
     * by the 401, and the challenge must lock after five wrong codes. If the
     * counter were rolled back this test would see six 401s instead.
     */
    @Test
    @Order(9)
    void failedAttemptsPersistAndLockChallenge() throws Exception {
        String email = "lock-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String challengeId = issueChallengeFor(email);
        String realCode = mail.latest(email).code();
        String wrongCode = "000000".equals(realCode) ? "111111" : "000000";

        for (int i = 0; i < 5; i++) {
            MvcResult r = verifyRaw(challengeId, wrongCode);
            assertThat(status(r)).as("attempt %s must be rejected with 401", i + 1).isEqualTo(401);
            assertThat(body(r).get("code").asText()).isEqualTo("INVALID_CODE");
        }

        MvcResult sixth = verifyRaw(challengeId, wrongCode);
        assertThat(sixth.getResponse().getStatus()).isEqualTo(400);
        assertThat(body(sixth).get("code").asText()).isEqualTo("TOO_MANY_ATTEMPTS");

        Integer attempts = jdbc.queryForObject(
                "SELECT attempts FROM a1_email_challenges WHERE environment = ? AND id = ?",
                Integer.class, "local", challengeId);
        assertThat(attempts).as("all five failures must be persisted, not rolled back")
                .isEqualTo(5);
    }

    private String issueChallengeFor(String email) throws Exception {
        Map<String, Object> req = new LinkedHashMap<>();
        req.put("email", email);
        req.put("purpose", "IDENTITY_DISCOVERY");
        req.put("request_key", requestKey());
        MvcResult result = mvc.perform(post("/auth/email/challenges")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(req)))
                .andReturn();
        assertThat(status(result)).isEqualTo(202);
        return body(result).get("challenge_id").asText();
    }

    private MvcResult verifyRaw(String challengeId, String code) throws Exception {
        return mvc.perform(post("/auth/email/challenges/" + challengeId + "/verify")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(
                                Map.of("code", code, "request_key", requestKey()))))
                .andReturn();
    }

    /**
     * Audit C5-A1-06: a request key is bound to a command and payload. Reusing it
     * for a different email, or for a different command, must be rejected instead
     * of returning the first request's outcome.
     */
    @Test
    @Order(10)
    void requestKeyIsBoundToCommandAndPayload() throws Exception {
        String key = requestKey();
        String first = "bind-a-" + UUID.randomUUID().toString().substring(0, 8) + "@example.com";
        String second = "bind-b-" + UUID.randomUUID().toString().substring(0, 8) + "@example.com";

        MvcResult ok = mvc.perform(post("/auth/email/challenges")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "email", first,
                                "purpose", "IDENTITY_DISCOVERY",
                                "request_key", key))))
                .andReturn();
        assertThat(status(ok)).isEqualTo(202);

        // Same key, different payload.
        MvcResult differentBody = mvc.perform(post("/auth/email/challenges")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "email", second,
                                "purpose", "IDENTITY_DISCOVERY",
                                "request_key", key))))
                .andReturn();
        assertThat(differentBody.getResponse().getStatus()).isEqualTo(409);
        assertThat(body(differentBody).get("code").asText()).isEqualTo("IDEMPOTENCY_KEY_REUSED");

        // Same key, different command.
        MvcResult differentCommand = mvc.perform(post("/auth/login")
                        .header("X-CSRF-Token", csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "proof_ref", "p1_whatever",
                                "keep_signed_in", false,
                                "request_key", key))))
                .andReturn();
        assertThat(differentCommand.getResponse().getStatus()).isEqualTo(409);
        assertThat(body(differentCommand).get("code").asText()).isEqualTo("COMMAND_MISMATCH");
    }

    /**
     * Audit C5-A1-07: the same event_key with different content is a conflict,
     * not a replay. It must be recorded and must not overwrite the projection.
     */
    @Test
    @Order(11)
    void inboxRecordsPayloadConflict() {
        relay.drainOnce(10_000); // settle pending

        String eventKey = Ulid.next();
        String aggregateId = Ulid.next();
        jdbc.update("""
                INSERT INTO a1_inbox (environment, consumer, event_key, payload_digest, processed_at, outcome)
                VALUES ('local',?,?,?,?,'APPLIED')
                """, OutboxRelay.CONSUMER, eventKey,
                sha256Hex("{\"k\":\"original\"}"),
                java.time.LocalDateTime.now(java.time.ZoneOffset.UTC));

        jdbc.update("""
                INSERT INTO a1_outbox
                  (event_key, environment, aggregate_type, aggregate_id,
                   aggregate_version, event_type, payload, created_at)
                VALUES (?,?,?,?,?,?,?,?)
                """, eventKey, "local", "CONFLICT_AGGREGATE", aggregateId, 1L,
                "CONFLICT_EVENT", "{\"k\":\"tampered\"}",
                java.time.LocalDateTime.now(java.time.ZoneOffset.UTC));

        int conflicts = relay.auditConflicts();
        assertThat(conflicts).as("mismatched payload must be recorded").isGreaterThanOrEqualTo(1);

        Integer rows = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_inbox_conflict
                WHERE event_key = ? AND stored_digest <> incoming_digest
                """, Integer.class, eventKey);
        assertThat(rows).isEqualTo(1);

        // The stored projection digest must remain the original one.
        String stored = jdbc.queryForObject("""
                SELECT payload_digest FROM a1_inbox WHERE consumer = ? AND event_key = ?
                """, String.class, OutboxRelay.CONSUMER, eventKey);
        assertThat(stored).isEqualTo(sha256Hex("{\"k\":\"original\"}"));
    }

    private static String sha256Hex(String value) {
        try {
            java.security.MessageDigest md = java.security.MessageDigest.getInstance("SHA-256");
            return java.util.HexFormat.of().formatHex(
                    md.digest(value.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
        } catch (java.security.NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    /**
     * Audit C5-A1-02: two callers racing on the same proof — exactly one may
     * create the account, the other must see PROOF_CONSUMED. Before the atomic
     * compute() both could pass the used==false check.
     */
    @Test
    @Order(12)
    void concurrentProofConsumptionOnlyOneWins() throws Exception {
        String email = "proof-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String challengeId = issueChallengeFor(email);
        String proof = verify(challengeId, mail.latest(email).code(), "CONFIRM_CREATE_OR_BIND");

        JsonNode boot = body(mvc.perform(get("/auth/bootstrap")).andReturn());
        String terms = boot.get("terms_version").asText();
        String privacy = boot.get("privacy_notice_version").asText();

        int callers = 2;
        ExecutorService pool = Executors.newFixedThreadPool(callers);
        CountDownLatch start = new CountDownLatch(1);
        List<Future<Integer>> futures = new ArrayList<>();

        for (int i = 0; i < callers; i++) {
            futures.add(pool.submit(() -> {
                String csrfToken = csrf();
                Map<String, Object> req = new LinkedHashMap<>();
                req.put("proof_ref", proof);
                req.put("terms_version", terms);
                req.put("privacy_notice_version", privacy);
                req.put("confirm_create", true);
                req.put("request_key", requestKey());
                start.await();
                return mvc.perform(post("/auth/register")
                                .header("X-CSRF-Token", csrfToken)
                                .contentType(MediaType.APPLICATION_JSON)
                                .content(json.writeValueAsString(req)))
                        .andReturn().getResponse().getStatus();
            }));
        }
        start.countDown();

        List<Integer> statuses = new ArrayList<>();
        for (Future<Integer> f : futures) {
            statuses.add(f.get(30, TimeUnit.SECONDS));
        }
        pool.shutdown();

        assertThat(statuses).as("exactly one register may consume the proof")
                .containsExactlyInAnyOrder(201, 401);
    }

    @Test
    @Order(2)
    void legacyRoutesStayGone() throws Exception {
        MvcResult legacy = mvc.perform(post("/api/v1/auth/refresh")
                        .contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andReturn();
        assertThat(status(legacy)).isEqualTo(404);
    }

    @Test
    @Order(3)
    void anonymousQueryCannotImpersonateSession() throws Exception {
        MvcResult anon = mvc.perform(get("/auth/session")
                        .queryParam("session_id", "01M90FGZ10N1ANG32TMV30MW5Q"))
                .andReturn();
        assertThat(status(anon)).isEqualTo(401);
    }

    /**
     * AUTH-A1-R3 / C5-R3-06 / AUTH-01 Q5: the product limit is ten live
     * sessions. A full account does not get an eleventh session and nothing is
     * revoked silently: the login returns a limited-purpose replacement intent
     * plus the user's own session list, and the explicit replacement revokes the
     * selected session and creates the new one atomically.
     */
    @Test
    @Order(13)
    void sessionCapIsTenAndOffersReplacement() throws Exception {
        String email = "cap-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String digest = sha256Hex("email:" + email);
        UserIdentity user = insertUserIdentity(digest, "ACTIVE");
        for (int i = 0; i < 10; i++) {
            insertActiveSession(user);
        }

        String proof = verify(issueChallengeFor(email),
                mail.latest(email).code(), "LOGIN");
        String loginKey = requestKey();
        MvcResult full = loginWithKey(proof, loginKey);
        assertThat(status(full)).isEqualTo(200);
        assertThat(full.getResponse().getHeader("Set-Cookie"))
                .as("a full account must not receive a session cookie").isNull();
        JsonNode fullBody = body(full);
        assertThat(fullBody.get("state").asText()).isEqualTo("REPLACEMENT_REQUIRED");
        String replacementRef = fullBody.get("replacement_ref").asText();
        assertThat(replacementRef).matches("^[0-7][0-9A-HJKMNP-TV-Z]{25}$");
        assertThat(fullBody.get("sessions").size()).isEqualTo(10);
        String selected = fullBody.get("sessions").get(0).get("session_id").asText();

        String replacementKey = requestKey();
        MvcResult replaced = replaceWithKey(replacementRef, selected, replacementKey);
        assertThat(status(replaced)).isEqualTo(200);
        assertThat(body(replaced).get("state").asText()).isEqualTo("SESSION_CREATED");
        assertThat(replaced.getResponse().getHeader("Set-Cookie")).isNotNull();
        Cookie installed = new Cookie("sw_a1_session", extractCookie(replaced.getResponse().getHeader("Set-Cookie")));
        String replacementPath = "/auth/receipts/" + replacementKey;
        MvcResult minimalReceipt = mvc.perform(get(replacementPath).param("command", "replace")).andReturn();
        assertThat(body(minimalReceipt).get("result_code").asText()).isEqualTo("SESSION_CREATED");
        assertThat(body(minimalReceipt).get("result_ref").isNull()).isTrue();
        MvcResult session = mvc.perform(get("/auth/session").cookie(installed)).andReturn();
        MvcResult ownedReceipt = mvc.perform(get(replacementPath).param("command", "replace").cookie(installed)).andReturn();
        assertThat(body(ownedReceipt).get("result_ref")).isEqualTo(body(session).get("session_id"));
        assertThat(ownedReceipt.getResponse().getHeader("Set-Cookie")).isNull();
        assertThat(status(mvc.perform(get(replacementPath).param("command", "replace")
                .cookie(otherBrowser(), installed)).andReturn())).isEqualTo(404);
        MvcResult replacementReplay = replaceWithKey(replacementRef, selected, replacementKey);
        assertThat(status(replacementReplay)).isEqualTo(409);
        assertThat(body(replacementReplay).get("code").asText()).isEqualTo("REAUTH_REQUIRED");
        assertThat(replacementReplay.getResponse().getHeader("Set-Cookie")).isNull();

        Integer active = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_auth_sessions
                WHERE environment = 'local' AND user_id = ? AND state = 'ACTIVE'
                """, Integer.class, user.userId());
        assertThat(active).as("one session is revoked and one created").isEqualTo(10);

        MvcResult reused = replace(replacementRef, selected);
        assertThat(status(reused)).isEqualTo(409);
        assertThat(body(reused).get("code").asText()).isEqualTo("REPLACEMENT_CONSUMED");

        // C5-R5-05: the public receipt lookup must not disclose the redeemable ref.
        MvcResult receiptLookup = mvc.perform(get("/auth/receipts/" + loginKey).param("command", "login")).andReturn();
        assertThat(status(receiptLookup)).isEqualTo(200);
        assertThat(body(receiptLookup).get("result_ref").isNull())
                .as("the replacement credential must not be readable from the receipt").isTrue();

        // C5-R5-05: replaying the login after the intent was consumed must not
        // return the credential again.
        MvcResult replay = loginWithKey(proof, loginKey);
        assertThat(status(replay)).isEqualTo(409);
        assertThat(body(replay).get("code").asText()).isEqualTo("REAUTH_REQUIRED");
    }

    private MvcResult replace(String replacementRef, String selectedSessionId) throws Exception {
        return replaceWithKey(replacementRef, selectedSessionId, requestKey());
    }

    private MvcResult replaceWithKey(String replacementRef, String selectedSessionId, String key) throws Exception {
        return mvc.perform(post("/auth/session-replacement")
                        .header("X-CSRF-Token", csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "replacement_ref", replacementRef,
                                "selected_session_id", selectedSessionId,
                                "request_key", key))))
                .andReturn();
    }

    /**
     * C5-R3-07: disabling an account must invalidate its existing sessions, not
     * only block new logins.
     */
    @Test
    @Order(14)
    void disabledAccountLosesExistingSession() throws Exception {
        String email = "suspended-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String digest = sha256Hex("email:" + email);
        UserIdentity user = insertUserIdentity(digest, "SUSPENDED");
        String secret = insertActiveSession(user);

        MvcResult session = mvc.perform(get("/auth/session")
                        .cookie(new Cookie("sw_a1_session", secret)))
                .andReturn();
        assertThat(status(session))
                .as("a disabled account must not keep using its session").isEqualTo(401);

        String proof = verify(issueChallengeFor(email),
                mail.latest(email).code(), "LOGIN");
        MvcResult login = login(proof);
        assertThat(status(login)).isEqualTo(403);
        assertThat(body(login).get("code").asText()).isEqualTo("ACCOUNT_NOT_ACTIVE");
    }

    /**
     * C5-R3-01: concurrent wrong codes must never push the attempt counter past
     * the cap. Exactly five callers get INVALID_CODE; the rest see the lock.
     */
    @Test
    @Order(15)
    void concurrentWrongCodesNeverExceedAttemptCap() throws Exception {
        String email = "race-lock-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String challengeId = issueChallengeFor(email);
        String realCode = mail.latest(email).code();
        String wrongCode = "000000".equals(realCode) ? "111111" : "000000";

        int callers = 10;
        ExecutorService pool = Executors.newFixedThreadPool(callers);
        CountDownLatch start = new CountDownLatch(1);
        List<Future<Integer>> futures = new ArrayList<>();
        for (int i = 0; i < callers; i++) {
            futures.add(pool.submit(() -> {
                start.await();
                return verifyRaw(challengeId, wrongCode).getResponse().getStatus();
            }));
        }
        start.countDown();

        int invalid = 0;
        int locked = 0;
        for (Future<Integer> f : futures) {
            int status = f.get(30, TimeUnit.SECONDS);
            if (status == 401) {
                invalid++;
            } else if (status == 400) {
                locked++;
            }
        }
        pool.shutdown();

        assertThat(invalid).as("exactly five wrong codes are counted").isEqualTo(5);
        assertThat(locked).as("the rest must see TOO_MANY_ATTEMPTS").isEqualTo(5);
        Integer attempts = jdbc.queryForObject(
                "SELECT attempts FROM a1_email_challenges WHERE environment = ? AND id = ?",
                Integer.class, "local", challengeId);
        assertThat(attempts).as("the counter may never exceed the cap").isEqualTo(5);
    }

    /**
     * C5-R5-01: an account disabled after the intent was issued must not be able
     * to redeem it, revoke a session or create a new one.
     */
    @Test
    @Order(16)
    void disabledAccountCannotRedeemReplacementIntent() throws Exception {
        String email = "cap-off-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String digest = sha256Hex("email:" + email);
        UserIdentity user = insertUserIdentity(digest, "ACTIVE");
        for (int i = 0; i < 10; i++) {
            insertActiveSession(user);
        }

        String proof = verify(issueChallengeFor(email),
                mail.latest(email).code(), "LOGIN");
        MvcResult full = login(proof);
        assertThat(status(full)).isEqualTo(200);
        String replacementRef = body(full).get("replacement_ref").asText();
        String selected = body(full).get("sessions").get(0).get("session_id").asText();

        jdbc.update("UPDATE a1_users SET status = 'SUSPENDED' WHERE environment = 'local' AND id = ?",
                user.userId());

        MvcResult denied = replace(replacementRef, selected);
        assertThat(status(denied)).isEqualTo(403);
        assertThat(body(denied).get("code").asText()).isEqualTo("ACCOUNT_NOT_ACTIVE");

        Integer active = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_auth_sessions
                WHERE environment = 'local' AND user_id = ? AND state = 'ACTIVE'
                """, Integer.class, user.userId());
        assertThat(active).as("nothing may be revoked or created").isEqualTo(10);
        String intentState = jdbc.queryForObject("""
                SELECT state FROM a1_auth_replacement_intents
                WHERE environment = 'local' AND replacement_digest = ?
                """, String.class, sha256Hex("replacement:" + replacementRef));
        assertThat(intentState).isEqualTo("OPEN");
    }

    /**
     * C5-R5-02: a session that expired after the list was shown cannot be
     * swapped for a fresh active session.
     */
    @Test
    @Order(17)
    void expiredSessionCannotBeReplaced() throws Exception {
        String email = "cap-old-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String digest = sha256Hex("email:" + email);
        UserIdentity user = insertUserIdentity(digest, "ACTIVE");
        for (int i = 0; i < 10; i++) {
            insertActiveSession(user);
        }

        String proof = verify(issueChallengeFor(email),
                mail.latest(email).code(), "LOGIN");
        MvcResult full = login(proof);
        String replacementRef = body(full).get("replacement_ref").asText();
        String selected = body(full).get("sessions").get(0).get("session_id").asText();

        jdbc.update("""
                UPDATE a1_auth_sessions SET idle_expires_at = ?
                WHERE environment = 'local' AND id = ?
                """, java.time.LocalDateTime.now(java.time.ZoneOffset.UTC).minusMinutes(1), selected);

        MvcResult denied = replace(replacementRef, selected);
        assertThat(status(denied)).isEqualTo(409);
        assertThat(body(denied).get("code").asText()).isEqualTo("SESSION_NOT_ACTIVE");

        Integer active = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_auth_sessions
                WHERE environment = 'local' AND user_id = ? AND state = 'ACTIVE'
                """, Integer.class, user.userId());
        assertThat(active).as("the expired session is untouched").isEqualTo(10);
    }

    /**
     * C5-R5-03: the proof credential is stored only as a digest.
     */
    @Test
    @Order(18)
    void proofIsStoredOnlyAsDigest() throws Exception {
        String email = "proof-digest-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        String challengeId = issueChallengeFor(email);
        String proof = verify(challengeId, mail.latest(email).code(), "CONFIRM_CREATE_OR_BIND");

        Integer byDigest = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_auth_proofs
                WHERE environment = 'local' AND proof_digest = ?
                """, Integer.class, sha256Hex("proof:" + proof));
        assertThat(byDigest).isEqualTo(1);

        Integer raw = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_auth_proofs
                WHERE environment = 'local' AND proof_digest = ?
                """, Integer.class, proof);
        assertThat(raw).as("the raw credential must never be stored").isZero();
    }

    /**
     * C5-R6-02: two different valid proofs for one address registering at the
     * same time must produce one account, one identity and one registration
     * event. The loser answers ALREADY_CREATED and must not leave a user row
     * without an identity behind.
     */
    @Test
    @Order(19)
    void concurrentRegistrationOfOneEmailLeavesNoOrphanUser() throws Exception {
        String email = "race-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        MvcResult boot = mvc.perform(get("/auth/bootstrap")).andReturn();
        JsonNode bootBody = body(boot);
        String terms = bootBody.get("terms_version").asText();
        String privacy = bootBody.get("privacy_notice_version").asText();

        String proofA = verify(issueChallengeFor(email),
                mail.latest(email).code(), "CONFIRM_CREATE_OR_BIND");
        String proofB = verify(issueChallengeFor(email),
                mail.latest(email).code(), "CONFIRM_CREATE_OR_BIND");
        assertThat(proofA).isNotEqualTo(proofB);

        ExecutorService pool = Executors.newFixedThreadPool(2);
        try {
            Future<Integer> first = pool.submit(() -> status(register(proofA, terms, privacy)));
            Future<Integer> second = pool.submit(() -> status(register(proofB, terms, privacy)));
            assertThat(List.of(first.get(30, TimeUnit.SECONDS), second.get(30, TimeUnit.SECONDS)))
                    .as("exactly one creation, the other is told the account exists")
                    .containsExactlyInAnyOrder(201, 200);
        } finally {
            pool.shutdownNow();
        }

        String digest = sha256Hex("email:" + email);
        Integer users = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_users u
                JOIN a1_login_identities i
                  ON i.environment = u.environment AND i.user_id = u.id
                WHERE u.environment = 'local' AND i.key_digest = ?
                """, Integer.class, digest);
        assertThat(users).as("no account without an identity may survive").isEqualTo(1);

        Integer identities = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_login_identities
                WHERE environment = 'local' AND key_digest = ?
                """, Integer.class, digest);
        assertThat(identities).isEqualTo(1);

        Integer events = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_outbox
                WHERE environment = 'local' AND event_type = 'USER_REGISTERED'
                  AND JSON_UNQUOTE(JSON_EXTRACT(payload, '$.user_id')) = ?
                """, Integer.class, jdbc.queryForObject("""
                SELECT u.public_id FROM a1_users u
                JOIN a1_login_identities i ON i.environment = u.environment AND i.user_id = u.id
                WHERE u.environment = 'local' AND i.key_digest = ?
                """, String.class, digest));
        assertThat(events).as("one registration event, not one per attempt").isEqualTo(1);
    }

    /**
     * A lost response is resolved by the minimal receipt. A replay never
     * issues or rotates a replacement credential.
     */
    @Test
    @Order(20)
    void replacementCredentialIsNeverStoredRaw() throws Exception {
        String email = "cap-digest-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        UserIdentity user = insertUserIdentity(sha256Hex("email:" + email), "ACTIVE");
        for (int i = 0; i < 10; i++) {
            insertActiveSession(user);
        }
        String proof = verify(issueChallengeFor(email), mail.latest(email).code(), "LOGIN");
        String loginKey = requestKey();
        MvcResult first = loginWithKey(proof, loginKey);
        assertThat(status(first)).isEqualTo(200);
        String rawRef = body(first).get("replacement_ref").asText();
        String selected = body(first).get("sessions").get(0).get("session_id").asText();

        Integer byDigest = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_auth_replacement_intents
                WHERE environment = 'local' AND replacement_digest = ?
                """, Integer.class, sha256Hex("replacement:" + rawRef));
        assertThat(byDigest).isEqualTo(1);
        Integer rawInIntents = jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_auth_replacement_intents
                WHERE environment = 'local' AND replacement_digest = ?
                """, Integer.class, rawRef);
        assertThat(rawInIntents).as("no raw credential in the intent table").isZero();

        String storedResultRef = jdbc.queryForObject("""
                SELECT result_ref FROM a1_auth_receipts
                WHERE environment = 'local' AND request_key = ?
                """, String.class, loginKey);
        assertThat(storedResultRef)
                .as("the receipt stores the digest, not the redeemable ref")
                .isNotEqualTo(rawRef)
                .isEqualTo(sha256Hex("replacement:" + rawRef));

        MvcResult replay = loginWithKey(proof, loginKey);
        assertThat(status(replay)).isEqualTo(409);
        assertThat(body(replay).get("code").asText()).isEqualTo("REAUTH_REQUIRED");
        assertThat(body(replay).hasNonNull("replacement_ref")).isFalse();

        Cookie other = otherBrowser();
        MvcResult bootstrap = mvc.perform(get("/auth/bootstrap").cookie(other)).andReturn();
        String otherCsrf = body(bootstrap).get("csrf_token").asText();
        MvcResult foreignReplacement = mvc.perform(post("/auth/session-replacement")
                        .cookie(other)
                        .header("X-CSRF-Token", otherCsrf)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of("replacement_ref", rawRef,
                                "selected_session_id", selected, "request_key", requestKey()))))
                .andReturn();
        assertThat(status(foreignReplacement)).isEqualTo(401);
        assertThat(body(foreignReplacement).get("code").asText()).isEqualTo("REPLACEMENT_INVALID");

        MvcResult redeemed = replace(rawRef, selected);
        assertThat(status(redeemed)).isEqualTo(200);
        assertThat(body(redeemed).get("state").asText()).isEqualTo("SESSION_CREATED");
    }

    /**
     * C5-R6-03: the valid-session list is recomputed before redemption.
     */
    @Test
    @Order(21)
    void replacementRejectsASessionThatExpiredMeanwhile() throws Exception {
        String email = "cap-list-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        UserIdentity user = insertUserIdentity(sha256Hex("email:" + email), "ACTIVE");
        for (int i = 0; i < 10; i++) {
            insertActiveSession(user);
        }
        String proof = verify(issueChallengeFor(email), mail.latest(email).code(), "LOGIN");
        String loginKey = requestKey();
        MvcResult first = loginWithKey(proof, loginKey);
        String rawRef = body(first).get("replacement_ref").asText();
        assertThat(body(first).get("sessions").size()).isEqualTo(10);
        String expiredId = body(first).get("sessions").get(3).get("session_id").asText();

        jdbc.update("""
                UPDATE a1_auth_sessions SET idle_expires_at = ?
                WHERE environment = 'local' AND id = ?
                """, java.time.LocalDateTime.now(java.time.ZoneOffset.UTC).minusMinutes(1), expiredId);

        MvcResult denied = replace(rawRef, expiredId);
        assertThat(status(denied)).isEqualTo(409);
        assertThat(body(denied).get("code").asText()).isEqualTo("SESSION_NOT_ACTIVE");
    }

    /**
     * The dev mailbox must not exist unless it is explicitly enabled: it hands
     * out the OTP of the simulated channel. Default profile → 404.
     */
    @Test
    @Order(22)
    void devMailboxIsAbsentByDefault() throws Exception {
        MvcResult result = mvc.perform(get("/auth/dev/mailbox")).andReturn();
        assertThat(status(result)).isEqualTo(404);
    }

    // ------------------------------------------------------------------ helpers

    private Cookie otherBrowser() {
        return new Cookie(AuthFlowService.COOKIE_NAME, authFlows.issue().secret());
    }

    private record UserIdentity(long userId, long identityId) {
    }

    private UserIdentity insertUserIdentity(String emailDigest, String status) {
        long userId = Ids.next();
        long identityId = Ids.next();
        java.time.LocalDateTime now = java.time.LocalDateTime.now(java.time.ZoneOffset.UTC);
        jdbc.update("""
                INSERT INTO a1_users (id, environment, public_id, status, created_at)
                VALUES (?,?,?,?,?)
                """, userId, "local", Ulid.next(), status, now);
        jdbc.update("""
                INSERT INTO a1_login_identities
                  (id, environment, provider, key_digest, user_id, email_display,
                   verified_at, created_at)
                VALUES (?,?,?,?,?,?,?,?)
                """, identityId, "local", "EMAIL", emailDigest, userId,
                "cap@example.com", now, now);
        return new UserIdentity(userId, identityId);
    }

    private String insertActiveSession(UserIdentity user) {
        String secret = Ulid.randomHex(32);
        java.time.LocalDateTime now = java.time.LocalDateTime.now(java.time.ZoneOffset.UTC);
        jdbc.update("""
                INSERT INTO a1_auth_sessions
                  (id, environment, user_id, identity_id, secret_digest, strength, state,
                   version, idle_expires_at, absolute_expires_at, created_at, revoked_at)
                VALUES (?,?,?,?,?,'EMAIL_LOW','ACTIVE',0,?,?,?,NULL)
                """, Ulid.next(), "local", user.userId(), user.identityId(),
                sha256Hex("session:" + secret), now.plusHours(2), now.plusHours(24), now);
        return secret;
    }

    private MvcResult login(String proof) throws Exception {
        return loginWithKey(proof, requestKey());
    }

    private MvcResult loginWithKey(String proof, String requestKey) throws Exception {
        return mvc.perform(post("/auth/login")
                        .header("X-CSRF-Token", csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "proof_ref", proof,
                                "keep_signed_in", false,
                                "request_key", requestKey))))
                .andReturn();
    }

    private String issueChallenge() throws Exception {
        Map<String, Object> req = new LinkedHashMap<>();
        req.put("email", EMAIL);
        req.put("purpose", "IDENTITY_DISCOVERY");
        req.put("request_key", requestKey());
        MvcResult result = mvc.perform(post("/auth/email/challenges")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(req)))
                .andReturn();
        assertThat(status(result)).isEqualTo(202);
        return body(result).get("challenge_id").asText();
    }

    private String verify(String challengeId, String code, String expectedNext) throws Exception {
        MvcResult result = mvc.perform(post("/auth/email/challenges/" + challengeId + "/verify")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(
                                Map.of("code", code, "request_key", requestKey()))))
                .andReturn();
        assertThat(status(result)).isEqualTo(200);
        JsonNode node = body(result);
        assertThat(node.get("next").asText()).isEqualTo(expectedNext);
        String proof = node.get("proof_ref").asText();
        assertThat(proof).isNotBlank();
        return proof;
    }

    // ------------------------------------------------- C5-R7 TX-03 / DB-01

    @Test
    void firstResponseAndReceiptShareTheAuthoritativeRequestId() throws Exception {
        String email = "reqid-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";

        // issue: capture the request_key so the receipt can be read back.
        String issueKey = requestKey();
        MvcResult issue = mvc.perform(post("/auth/email/challenges")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "email", email,
                                "purpose", "IDENTITY_DISCOVERY",
                                "request_key", issueKey))))
                .andReturn();
        assertThat(status(issue)).isEqualTo(202);
        String issueRequestId = body(issue).get("request_id").asText();
        assertThat(receiptRequestId(issueKey)).isEqualTo(issueRequestId);

        String challengeId = body(issue).get("challenge_id").asText();
        String code = mail.latest(email).code();
        String verifyKey = requestKey();
        MvcResult verified = mvc.perform(post("/auth/email/challenges/" + challengeId + "/verify")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "code", code, "request_key", verifyKey))))
                .andReturn();
        assertThat(status(verified)).isEqualTo(200);
        assertThat(receiptRequestId(verifyKey))
                .as("verify response request_id is the receipt's authoritative id")
                .isEqualTo(body(verified).get("request_id").asText());
    }

    @Test
    void interruptedRegistrationBeforeCommitKeepsIntentAndAllowsSafeResume() {
        String email = "tx-rollback-" + requestKey() + "@example.com";
        A1Dtos.RegisterRequest request = registrationIntent(email);
        AtomicBoolean connectionAborted = new AtomicBoolean();
        AuthService interrupted = authAtReceiptCommit(request.requestKey(), new TransactionSynchronization() {
            @Override
            public void beforeCommit(boolean readOnly) {
                try {
                    DataSourceUtils.getConnection(jdbc.getDataSource()).abort(Runnable::run);
                    connectionAborted.set(true);
                } catch (SQLException failure) {
                    throw new IllegalStateException("failed to interrupt the test connection", failure);
                }
            }
        });

        assertThatThrownBy(() -> interrupted.register(browser.flow(), request)).isInstanceOf(RuntimeException.class);
        assertThat(connectionAborted).isTrue();
        A1Dtos.ReceiptResponse receipt = auth.receiptFor(browser.flow(), null, request.requestKey(), "register");
        assertThat(receipt.state()).isEqualTo("UNKNOWN");
        assertThat(receipt.originalHttpStatus()).isNull();
        assertThat(receipt.resultRef()).isNull();
        assertThat(receipt.resultCode()).isNull();
        assertThat(identityCount(email)).isZero();

        A1Dtos.RegisterResponse recovered = auth.register(browser.flow(), request);
        assertThat(recovered.requestId()).isEqualTo(receipt.requestId());
        assertThat(recovered.accountState()).isEqualTo("CREATED");
        assertOneRegistration(email, recovered.userId());
    }

    @Test
    void interruptedRegistrationAfterCommitReadsTheOriginalOutcome() {
        String email = "tx-committed-" + requestKey() + "@example.com";
        A1Dtos.RegisterRequest request = registrationIntent(email);
        AuthService interrupted = authAtReceiptCommit(request.requestKey(), new TransactionSynchronization() {
            @Override
            public void afterCommit() {
                throw new IllegalStateException("response lost after commit");
            }
        });

        assertThatThrownBy(() -> interrupted.register(browser.flow(), request)).hasMessage("response lost after commit");
        A1Dtos.ReceiptResponse receipt = auth.receiptFor(browser.flow(), null, request.requestKey(), "register");
        assertThat(receipt.originalHttpStatus()).isEqualTo(201);
        A1Dtos.RegisterResponse recovered = auth.register(browser.flow(), request);
        assertThat(recovered.requestId()).isEqualTo(receipt.requestId());
        assertThat(recovered.userId()).isEqualTo(receipt.resultRef());
        assertOneRegistration(email, recovered.userId());
    }

    @Test
    void concurrentRegistrationForOneKeyCommitsOneResult() throws Exception {
        String email = "tx-concurrent-" + requestKey() + "@example.com";
        A1Dtos.RegisterRequest request = registrationIntent(email);
        CountDownLatch firstBeforeCommit = new CountDownLatch(1);
        CountDownLatch allowCommit = new CountDownLatch(1);
        CountDownLatch secondStarted = new CountDownLatch(1);
        AuthService first = authAtReceiptCommit(request.requestKey(), new TransactionSynchronization() {
            @Override
            public void beforeCommit(boolean readOnly) {
                firstBeforeCommit.countDown();
                try {
                    if (!allowCommit.await(10, TimeUnit.SECONDS)) throw new IllegalStateException("commit wait timed out");
                } catch (InterruptedException interrupted) {
                    Thread.currentThread().interrupt();
                    throw new IllegalStateException(interrupted);
                }
            }
        });

        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            Future<A1Dtos.RegisterResponse> original = executor.submit(() -> first.register(browser.flow(), request));
            Future<A1Dtos.RegisterResponse> duplicate;
            try {
                assertThat(firstBeforeCommit.await(10, TimeUnit.SECONDS)).isTrue();
                duplicate = executor.submit(() -> {
                    secondStarted.countDown();
                    return auth.register(browser.flow(), request);
                });
                assertThat(secondStarted.await(10, TimeUnit.SECONDS)).isTrue();
                assertThat(auth.receiptFor(browser.flow(), null, request.requestKey(), "register").state()).isEqualTo("UNKNOWN");
                assertThat(identityCount(email)).isZero();
            } finally {
                allowCommit.countDown();
            }
            A1Dtos.RegisterResponse committed = original.get(10, TimeUnit.SECONDS);
            assertThat(duplicate.get(10, TimeUnit.SECONDS)).isEqualTo(committed);
            assertOneRegistration(email, committed.userId());
        }
    }

    @Test
    void repeatedRejectedVerificationRecordsOneAttempt() throws Exception {
        String email = "tx-rejected-" + requestKey() + "@example.com";
        A1Dtos.IssueResponse issue = auth.issue(browser.flow(), new A1Dtos.IssueRequest(email, "IDENTITY_DISCOVERY", requestKey()));
        String wrongCode = "100000".equals(mail.latest(email).code()) ? "100001" : "100000";
        String key = requestKey();
        String payload = json.writeValueAsString(Map.of("code", wrongCode, "request_key", key));
        List<String> responseRequestIds = new ArrayList<>();

        for (int i = 0; i < 2; i++) {
            MvcResult rejected = mvc.perform(post("/auth/email/challenges/" + issue.challengeId() + "/verify")
                    .contentType(MediaType.APPLICATION_JSON).content(payload)).andReturn();
            assertThat(status(rejected)).isEqualTo(401);
            assertThat(body(rejected).get("code").asText()).isEqualTo("INVALID_CODE");
            responseRequestIds.add(body(rejected).get("request_id").asText());
        }

        A1Dtos.ReceiptResponse receipt = auth.receiptFor(browser.flow(), null, key, "verify");
        assertThat(receipt.state()).isEqualTo("REJECTED");
        assertThat(receipt.originalHttpStatus()).isEqualTo(401);
        assertThat(receipt.resultCode()).isEqualTo("INVALID_CODE");
        assertThat(responseRequestIds).containsExactly(receipt.requestId(), receipt.requestId());
        assertThat(jdbc.queryForObject("""
                SELECT attempts FROM a1_email_challenges WHERE environment = 'local' AND id = ?
                """, Integer.class, issue.challengeId())).isEqualTo(1);
    }

    private A1Dtos.RegisterRequest registrationIntent(String email) {
        A1Dtos.IssueResponse issue = auth.issue(browser.flow(), new A1Dtos.IssueRequest(email, "IDENTITY_DISCOVERY", requestKey()));
        A1Dtos.VerifyResponse proof = auth.verify(browser.flow(), issue.challengeId(),
                new A1Dtos.VerifyRequest(mail.latest(email).code(), requestKey()));
        return new A1Dtos.RegisterRequest(proof.proofRef(), Ulid.next(), Ulid.next(), true, requestKey());
    }

    private AuthService authAtReceiptCommit(String key, TransactionSynchronization fault) {
        JdbcTemplate instrumented = new JdbcTemplate(jdbc.getDataSource()) {
            @Override
            public int update(String sql, Object... args) {
                int changed = super.update(sql, args);
                if (sql.stripLeading().startsWith("UPDATE a1_auth_receipts") && key.equals(args[args.length - 1])) {
                    TransactionSynchronizationManager.registerSynchronization(fault);
                }
                return changed;
            }
        };
        return new AuthService(instrumented, mail, csrfService, transactions, "local", null, 0);
    }

    private int identityCount(String email) {
        return jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_login_identities WHERE environment = 'local' AND email_display = ?
                """, Integer.class, email);
    }

    private void assertOneRegistration(String email, String userId) {
        assertThat(identityCount(email)).isEqualTo(1);
        assertThat(jdbc.queryForObject("""
                SELECT COUNT(*) FROM a1_outbox
                WHERE environment = 'local' AND aggregate_id = ? AND event_type = 'USER_REGISTERED'
                """, Integer.class, userId)).isEqualTo(1);
    }

    @Test
    void sessionAndReplacementCannotBindAnotherUsersIdentity() {
        UserIdentity owner = insertUserIdentity(
                sha256Hex("email:owner-" + UUID.randomUUID() + "@example.com"), "ACTIVE");
        UserIdentity other = insertUserIdentity(
                sha256Hex("email:other-" + UUID.randomUUID() + "@example.com"), "ACTIVE");
        java.time.LocalDateTime now = java.time.LocalDateTime.now(java.time.ZoneOffset.UTC);

        // session: owner user_id + other identity_id must violate the composite FK.
        assertThatThrownBy(() -> jdbc.update("""
                INSERT INTO a1_auth_sessions
                  (id, environment, user_id, identity_id, secret_digest, strength, state,
                   version, idle_expires_at, absolute_expires_at, created_at, revoked_at)
                VALUES (?,?,?,?,?,'EMAIL_LOW','ACTIVE',0,?,?,?,NULL)
                """, Ulid.next(), "local", owner.userId(), other.identityId(),
                sha256Hex("session:" + Ulid.randomHex(32)),
                now.plusHours(2), now.plusHours(24), now))
                .as("DB-01: a session cannot cross-attach another account's identity")
                .isInstanceOf(org.springframework.dao.DataIntegrityViolationException.class);

        // replacement intent: same negative case.
        assertThatThrownBy(() -> jdbc.update("""
                INSERT INTO a1_auth_replacement_intents
                  (environment, replacement_digest, user_id, identity_id, keep_signed_in,
                   state, expires_at, created_at)
                VALUES ('local', ?, ?, ?, 0, 'OPEN', ?, ?)
                """, Ulid.next(), owner.userId(), other.identityId(),
                now.plusMinutes(10), now))
                .as("DB-01: a replacement intent cannot cross-attach another account's identity")
                .isInstanceOf(org.springframework.dao.DataIntegrityViolationException.class);

        // Correctly paired rows still insert (positive control).
        assertThatCode(() -> insertActiveSession(owner)).doesNotThrowAnyException();
    }

    private String receiptRequestId(String requestKey) {
        return jdbc.queryForObject("""
                SELECT request_id FROM a1_auth_receipts
                WHERE environment = 'local' AND request_key = ?
                """, String.class, requestKey);
    }

    private MvcResult register(String proof, String terms, String privacy) throws Exception {
        Map<String, Object> req = new LinkedHashMap<>();
        req.put("proof_ref", proof);
        req.put("terms_version", terms);
        req.put("privacy_notice_version", privacy);
        req.put("confirm_create", true);
        req.put("request_key", requestKey());
        return mvc.perform(post("/auth/register")
                        .header("X-CSRF-Token", csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(req)))
                .andReturn();
    }

    private static String extractCookie(String setCookie) {
        String first = setCookie.split(";", 2)[0];
        return first.substring(first.indexOf('=') + 1);
    }
}

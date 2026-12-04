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
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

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

import static org.assertj.core.api.Assertions.assertThat;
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
    private org.springframework.jdbc.core.JdbcTemplate jdbc;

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

        // ---------- replayed login key returns the receipt and mints no new secret (A1R9-10) ----------
        MvcResult replayLogin = mvc.perform(post("/auth/login")
                        .header("X-CSRF-Token", csrf())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "proof_ref", proofForLogin,
                                "keep_signed_in", false,
                                "request_key", loginKey))))
                .andReturn();
        assertThat(status(replayLogin)).isEqualTo(200);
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
        MvcResult logout = mvc.perform(post("/auth/logout")
                        .header("X-CSRF-Token", csrf())
                        .cookie(new Cookie("sw_a1_session", cookieValue))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of("request_key", requestKey()))))
                .andReturn();
        assertThat(status(logout)).isEqualTo(200);
        assertThat(body(logout).get("state").asText()).isEqualTo("REVOKED");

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
     * A1R9-08: an UNKNOWN outcome must expose no original HTTP status, result code
     * or result ref. The row is inserted directly because a real crash cannot be
     * simulated in-process; the shape contract is what this asserts.
     */
    @Test
    @Order(7)
    void unknownReceiptExposesNoOutcome() throws Exception {
        String key = "unknown-" + UUID.randomUUID().toString().replace("-", "");
        jdbc.update("""
                INSERT INTO a1_auth_receipts
                  (environment, request_key, request_id, command, state, created_at)
                VALUES (?,?,?,'register','UNKNOWN',?)
                """, "local", key, Ulid.next(),
                java.time.LocalDateTime.now(java.time.ZoneOffset.UTC));

        MvcResult result = mvc.perform(get("/auth/receipts/" + key)).andReturn();
        assertThat(status(result)).isEqualTo(200);
        JsonNode body = body(result);
        assertThat(body.get("state").asText()).isEqualTo("UNKNOWN");
        assertThat(body.get("result_ref").isNull()).as("no result_ref for UNKNOWN").isTrue();
        assertThat(body.get("result_code").isNull()).as("no result_code for UNKNOWN").isTrue();
        assertThat(body.get("original_http_status").isNull())
                .as("no original status for UNKNOWN").isTrue();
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
                VALUES (?,?,?,?,?,?,CAST(? AS JSON),?)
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
                INSERT INTO a1_inbox (consumer, event_key, payload_digest, processed_at)
                VALUES (?,?,?,?)
                """, OutboxRelay.CONSUMER, eventKey,
                sha256Hex("{\"k\":\"original\"}"),
                java.time.LocalDateTime.now(java.time.ZoneOffset.UTC));

        jdbc.update("""
                INSERT INTO a1_outbox
                  (event_key, environment, aggregate_type, aggregate_id,
                   aggregate_version, event_type, payload, created_at)
                VALUES (?,?,?,?,?,?,CAST(? AS JSON),?)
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

    // ------------------------------------------------------------------ helpers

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

package com.studyweave.gateway;

import com.fasterxml.jackson.databind.JsonNode;
import com.studyweave.a0.StudyweaveA0Application;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

import java.math.BigDecimal;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest(classes = StudyweaveA0Application.class, webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "studyweave.gateway-admission.service-key=isolated_gateway_shared_key_1234567890")
@ActiveProfiles({"a1", "gateway-admission"})
class GatewaySendAdmissionTest {
    private static final String SERVICE_KEY = "isolated_gateway_shared_key_1234567890";
    private static final String ACTOR = "work-actor";
    private static final String DISPATCH = "a".repeat(64);
    private static final String CANONICAL = "b".repeat(64);
    private static final String WIRE = "c".repeat(64);

    @Autowired private TestRestTemplate http;
    @Autowired private JdbcTemplate jdbc;

    private final String run = UUID.randomUUID().toString();

    @Test
    void aPermitCommitsOneGrantAndCannotBeReplayed() throws Exception {
        budget("root", "2.00000003");
        budget("project", "2.00000003");
        permit("first", "1.00000001", 0, "root", "project");

        var responses = race(() -> claim("first", "one"), () -> claim("first", "two"));
        assertThat(responses).extracting(response -> response.getStatusCode().value())
                .containsExactlyInAnyOrder(200, 409);
        var grant = responses.stream().filter(response -> response.getStatusCode().value() == 200)
                .findFirst().orElseThrow().getBody();
        assertThat(grant.path("permit_ref").asText()).isEqualTo(ref("first"));
        assertThat(grant.path("decision").asText()).isEqualTo("SEND_STARTED");
        assertThat(grant.path("attempt_id").asText()).isEqualTo(jdbc.queryForObject("""
                SELECT attempt_id FROM gateway_send_permits WHERE environment='test' AND permit_ref=?
                """, String.class, ref("first")));
        assertThat(claim("first", "later").getBody().path("decision").asText()).isEqualTo("ALREADY_CONSUMED");
        assertThat(held("root")).isEqualByComparingTo("1.00000001");
        assertThat(held("project")).isEqualByComparingTo("1.00000001");
    }

    @Test
    void concurrentExecutionsCannotOverdrawASharedCap() throws Exception {
        budget("root", "1.00000001");
        permit("first", "1.00000001", 0, "root");
        permit("second", "1.00000001", 0, "root");
        var responses = race(() -> claim("first", "one"), () -> claim("second", "two"));
        assertThat(responses).extracting(response -> response.getStatusCode().value())
                .containsExactlyInAnyOrder(200, 429);
        assertThat(held("root")).isEqualByComparingTo("1.00000001");
    }

    @Test
    void denialByLaterBudgetRollsBackEarlierHold() {
        budget("a-first", "10");
        budget("z-last", "1.00000000");
        permit("first", "1.00000001", 0, "a-first", "z-last");
        assertThat(claim("first", "one").getBody().path("decision").asText())
                .isEqualTo("INSUFFICIENT_PLATFORM_BUDGET");
        assertThat(held("a-first")).isZero();
        assertThat(held("z-last")).isZero();
        assertThat(state("first")).isEqualTo("AUTHORIZED");
    }

    @Test
    void deniedIdentityPayloadEnvironmentExpiryAndYcNeverReserve() {
        budget("root", "10");
        permit("first", "1", 0, "root");
        permit("yc", "1", 1, "root");
        permit("expired", "1", 0, "root");
        permit("revoked", "1", 0, "root");
        jdbc.update("UPDATE gateway_send_permits SET expires_at=UTC_TIMESTAMP(6) WHERE permit_ref=?", ref("expired"));
        jdbc.update("UPDATE gateway_send_permits SET state='REVOKED' WHERE permit_ref=?", ref("revoked"));

        assertThat(post("first", "one", ACTOR, WIRE, "test", "gateway-user-not-service").getStatusCode().value())
                .isEqualTo(401);
        assertThat(post("first", "one", "different-actor", WIRE, "test", SERVICE_KEY).getStatusCode().value())
                .isEqualTo(403);
        assertThat(post("first", "one", ACTOR, CANONICAL, "test", SERVICE_KEY).getStatusCode().value())
                .isEqualTo(403);
        assertThat(post("first", "one", ACTOR, WIRE, "production", SERVICE_KEY).getStatusCode().value())
                .isEqualTo(400);
        assertThat(claim("yc", "one").getBody().path("decision").asText()).isEqualTo("YC_AUTHORITY_UNAVAILABLE");
        assertThat(claim("expired", "one").getBody().path("decision").asText()).isEqualTo("EXPIRED_AUTHORIZATION");
        assertThat(claim("revoked", "one").getBody().path("decision").asText()).isEqualTo("UNAUTHORIZED_ATTEMPT");
        assertThat(held("root")).isZero();
    }

    @Test
    void duplicateAttemptOnDifferentPermitCannotLeakAHold() {
        budget("one", "3");
        budget("two", "3");
        permit("first", "1", 0, "one");
        permit("second", "1", 0, "two");
        assertThat(claim("first", "same").getStatusCode().value()).isEqualTo(200);
        assertThat(claim("second", "same").getStatusCode().value()).isEqualTo(409);
        assertThat(held("one")).isEqualByComparingTo("1");
        assertThat(held("two")).isZero();
        assertThat(state("second")).isEqualTo("AUTHORIZED");
    }

    @Test
    void zeroCostStillRequiresAnActiveBudgetInTheAuthorizedCurrency() {
        budget("active", "0");
        budget("frozen", "10");
        budget("ended", "10");
        budget("foreign", "10");
        permit("free", "0", 0, "active");
        permit("frozen", "0", 0, "frozen");
        permit("ended", "0", 0, "ended");
        permit("foreign", "0", 0, "foreign");
        permit("missing", "0", 0);
        jdbc.update("UPDATE gateway_platform_budgets SET state='FROZEN' WHERE budget_id=?", ref("frozen"));
        jdbc.update("UPDATE gateway_platform_budgets SET ends_at=UTC_TIMESTAMP(6) WHERE budget_id=?", ref("ended"));
        jdbc.update("UPDATE gateway_platform_budgets SET currency='USD' WHERE budget_id=?", ref("foreign"));

        assertThat(claim("free", "allowed").getStatusCode().value()).isEqualTo(200);
        for (String blocked : new String[]{"frozen", "ended", "foreign", "missing"}) {
            assertThat(claim(blocked, blocked).getStatusCode().value()).isEqualTo(429);
            assertThat(state(blocked)).isEqualTo("AUTHORIZED");
        }
    }

    private java.util.List<ResponseEntity<JsonNode>> race(Callable<ResponseEntity<JsonNode>> first,
                                                          Callable<ResponseEntity<JsonNode>> second) throws Exception {
        var ready = new CountDownLatch(2);
        var start = new CountDownLatch(1);
        try (var pool = Executors.newFixedThreadPool(2)) {
            var a = pool.submit(() -> {
                ready.countDown();
                start.await();
                return first.call();
            });
            var b = pool.submit(() -> {
                ready.countDown();
                start.await();
                return second.call();
            });
            boolean bothReady = ready.await(5, TimeUnit.SECONDS);
            start.countDown();
            assertThat(bothReady).isTrue();
            return java.util.List.of(a.get(15, TimeUnit.SECONDS), b.get(15, TimeUnit.SECONDS));
        }
    }

    private String ref(String suffix) {
        return run + "-" + suffix;
    }

    private void budget(String id, String cap) {
        jdbc.update("""
                INSERT INTO gateway_platform_budgets(environment,budget_id,currency,starts_at,state,cap)
                VALUES ('test',?,'CNY',UTC_TIMESTAMP(6)-INTERVAL 1 DAY,'ACTIVE',?)
                """, ref(id), new BigDecimal(cap));
    }

    private void permit(String id, String max, long yc, String... budgets) {
        jdbc.update("""
                INSERT INTO gateway_send_permits(environment,permit_ref,execution_id,actor_id,dispatch_sha256,
                    canonical_payload_sha256,wire_payload_sha256,currency,max_cost,max_yc,expires_at,state)
                VALUES ('test',?,?,?,?,?,?,'CNY',?,?,UTC_TIMESTAMP(6)+INTERVAL 10 MINUTE,'AUTHORIZED')
                """, ref(id), ref("execution-" + id), ACTOR, DISPATCH, CANONICAL, WIRE, new BigDecimal(max), yc);
        for (String budget : budgets) {
            jdbc.update("INSERT INTO gateway_permit_budgets VALUES ('test',?,?)", ref(id), ref(budget));
        }
    }

    private ResponseEntity<JsonNode> claim(String id, String attempt) {
        return post(id, attempt, ACTOR, WIRE, "test", SERVICE_KEY);
    }

    private ResponseEntity<JsonNode> post(String id, String attempt, String actor, String wire, String env, String key) {
        var headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.setBearerAuth(key);
        var body = Map.of("environment", env, "execution_id", ref("execution-" + id), "attempt_id", ref(attempt),
                "actor_id", actor, "dispatch_sha256", DISPATCH, "canonical_payload_sha256", CANONICAL,
                "wire_payload_sha256", wire);
        return http.postForEntity("/internal/model-dispatch/permits/" + ref(id) + "/claim",
                new HttpEntity<>(body, headers), JsonNode.class);
    }

    private BigDecimal held(String id) {
        return jdbc.queryForObject("SELECT held FROM gateway_platform_budgets WHERE environment='test' AND budget_id=?",
                BigDecimal.class, ref(id));
    }

    private String state(String id) {
        return jdbc.queryForObject("SELECT state FROM gateway_send_permits WHERE environment='test' AND permit_ref=?",
                String.class, ref(id));
    }
}

package com.studyweave.yc;

import com.fasterxml.jackson.databind.JsonNode;
import com.studyweave.a0.StudyweaveA0Application;
import com.studyweave.a1.Ulid;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

import java.time.Instant;
import java.time.LocalDateTime;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest(classes = StudyweaveA0Application.class, webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "studyweave.yc-issuance.service-key=isolated_yc_fulfillment_key_1234567890")
@ActiveProfiles({"a1", "yc-issuance"})
class YcMembershipFulfillmentTest {
    private static final String KEY = "isolated_yc_fulfillment_key_1234567890";
    private static final long AMOUNT = 9_007_199_254_740_993L;

    @Autowired private TestRestTemplate http;
    @Autowired private JdbcTemplate jdbc;

    private final String contract = UUID.randomUUID().toString();
    private final String account = Ulid.next();

    @Test
    void concurrentActivationAndReplayCommitOneOriginalGrantAndReceipt() throws Exception {
        account("local", "ACTIVE");
        terms(contract, "VERIFIED", 3);

        var start = new CountDownLatch(1);
        Callable<ResponseEntity<JsonNode>> activate = () -> {
            if (!start.await(5, TimeUnit.SECONDS)) throw new IllegalStateException("activation race did not start");
            return fulfill(contract, 0, KEY);
        };
        try (var pool = Executors.newFixedThreadPool(2)) {
            var first = pool.submit(activate);
            var second = pool.submit(activate);
            start.countDown();
            var winner = first.get(15, TimeUnit.SECONDS);
            assertThat(winner.getStatusCode().value()).isEqualTo(200);
            assertThat(second.get(15, TimeUnit.SECONDS).getBody()).isEqualTo(winner.getBody());
            JsonNode receipt = winner.getBody().path("receipt");
            assertThat(receipt.path("committed_yc").asText()).isEqualTo(Long.toString(AMOUNT));
            assertThat(receipt.path("committed_yc").isTextual()).isTrue();
            assertThat(receipt.path("recorded_at")).isEqualTo(receipt.path("period_start"));
            assertThat(available(receipt.path("grant_id").asText())).isEqualTo(AMOUNT);
            assertThat(issuances()).isEqualTo(1);

            // Even a closed account keeps its original committed result. A new period may not issue.
            jdbc.update("UPDATE a1_users SET status='CLOSED' WHERE environment='local' AND public_id=?", account);
            assertThat(fulfill(contract, 0, KEY).getBody()).isEqualTo(winner.getBody());
            assertThat(fulfill(contract, 1, KEY).getBody().path("outcome").asText())
                    .isEqualTo("AUTHORITY_UNAVAILABLE");
        }
    }

    @Test
    void serviceCredentialVerifiedTermsAccountEnvironmentAndNonoverlapAreEnforced() {
        account("other-test", "ACTIVE");
        terms(contract, "SUSPENDED", 3);
        assertThat(fulfill(contract, 0, "isolated_gateway_other_key_1234567890").getStatusCode().value()).isEqualTo(401);
        assertThat(fulfill("missing-" + contract, 0, KEY).getStatusCode().value()).isEqualTo(404);
        assertThat(fulfill(contract, 0, KEY).getStatusCode().value()).isEqualTo(409);

        account("local", "ACTIVE");
        assertThat(fulfill(contract, 0, KEY).getStatusCode().value()).isEqualTo(409);
        jdbc.update("UPDATE yc_membership_terms SET authorization_state='VERIFIED' WHERE contract_ref=?", contract);
        jdbc.update("UPDATE a1_users SET status='CLOSED' WHERE environment='local' AND public_id=?", account);
        assertThat(fulfill(contract, 0, KEY).getStatusCode().value()).isEqualTo(409);
        jdbc.update("UPDATE a1_users SET status='ACTIVE' WHERE environment='local' AND public_id=?", account);
        assertThat(fulfill(contract, 3, KEY).getStatusCode().value()).isEqualTo(400);
        assertThat(fulfill(contract, 1, KEY).getBody().path("outcome").asText()).isEqualTo("NOT_DUE");
        assertThat(issuances()).isZero();
        assertThat(fulfill(contract, 0, KEY).getStatusCode().value()).isEqualTo(200);

        String second = contract + "-second";
        terms(second, "VERIFIED", 1);
        assertThat(fulfill(second, 0, KEY).getStatusCode().value()).isEqualTo(409);
        assertThat(issuances()).isEqualTo(1);
    }

    @Test
    void lateCurrentPeriodKeepsOriginalExpiryAndPastPeriodGoesToRemedy() {
        account("local", "ACTIVE");
        terms(contract, "VERIFIED", 12);
        assertThat(fulfill(contract, 0, KEY).getStatusCode().value()).isEqualTo(200);
        LocalDateTime historical = jdbc.queryForObject("SELECT UTC_TIMESTAMP(6)", LocalDateTime.class)
                .minusMonths(2).minusDays(7);
        rewindFirstPeriod(historical);

        var late = fulfill(contract, 2, KEY);
        assertThat(late.getStatusCode().value()).isEqualTo(200);
        assertThat(late.getBody().path("outcome").asText()).isEqualTo("ISSUED");
        var receipt = late.getBody().path("receipt");
        assertThat(Instant.parse(receipt.path("period_start").asText()))
                .isBefore(Instant.parse(receipt.path("recorded_at").asText()));
        assertThat(lotExpiry(receipt.path("grant_id").asText())).isEqualTo(YcMembershipFulfillment.boundary(historical, 3));
        assertThat(fulfill(contract, 3, KEY).getBody().path("outcome").asText()).isEqualTo("NOT_DUE");

        var missed = fulfill(contract, 1, KEY);
        assertThat(missed.getStatusCode().value()).isEqualTo(200);
        assertThat(missed.getBody().path("outcome").asText()).isEqualTo("RESOLUTION_REQUIRED");
        assertThat(missed.getBody().path("receipt").path("grant_id").isNull()).isTrue();
        assertThat(fulfill(contract, 1, KEY).getBody()).isEqualTo(missed.getBody());
        assertThat(issuances()).isEqualTo(2);
    }

    @Test
    void lotConflictRollsBackActivationAndNewGrant() {
        account("local", "ACTIVE");
        terms(contract, "VERIFIED", 1);
        jdbc.update("INSERT INTO yc_wallets VALUES ('test',?,'ACTIVE')", account);
        jdbc.update("""
                INSERT INTO yc_grants VALUES ('test',?,'other','other','other',
                    'TOKEN_PACK_PURCHASE',1,'LOCAL_MODEL','fixture-price')
                """, account);
        jdbc.update("""
                INSERT INTO yc_lots(environment,account_id,lot_id,grant_id,effective_from,state,face_yc,available_yc)
                VALUES ('test',?,?,'other',UTC_TIMESTAMP(6),'ACTIVE',1,1)
                """, account, "member:" + contract + ":BASE:0");

        assertThat(fulfill(contract, 0, KEY).getStatusCode().value()).isEqualTo(500);
        assertThat(jdbc.queryForObject("SELECT activated_at FROM yc_membership_terms WHERE contract_ref=?",
                LocalDateTime.class, contract)).isNull();
        assertThat(jdbc.queryForObject("SELECT COUNT(*) FROM yc_membership_receipts WHERE contract_ref=?",
                Integer.class, contract)).isZero();
        assertThat(issuances()).isZero();
    }

    @Test
    void billingBoundariesUseOriginalShanghaiAnchorAcrossTruncationAndUtcDateChanges() {
        LocalDateTime anchor = LocalDateTime.parse("2028-01-30T17:15:30.123456");
        assertThat(YcMembershipFulfillment.boundary(anchor, 1)).isEqualTo("2028-02-28T17:15:30.123456");
        assertThat(YcMembershipFulfillment.boundary(anchor, 2)).isEqualTo("2028-03-30T17:15:30.123456");
        assertThat(YcMembershipFulfillment.boundary(anchor, 3)).isEqualTo("2028-04-29T17:15:30.123456");
    }

    private ResponseEntity<JsonNode> fulfill(String target, int index, String token) {
        HttpHeaders headers = new HttpHeaders();
        headers.setBearerAuth(token);
        return http.postForEntity("/internal/billing/yc-memberships/{contract}/periods/{index}",
                new HttpEntity<>(headers), JsonNode.class, target, index);
    }

    private void account(String environment, String status) {
        jdbc.update("""
                INSERT INTO a1_users(id,environment,public_id,status,created_at)
                VALUES (?,?,?, ?, UTC_TIMESTAMP(6))
                """, UUID.randomUUID().getMostSignificantBits() & Long.MAX_VALUE, environment, account, status);
    }

    private void terms(String target, String state, int months) {
        jdbc.update("""
                INSERT INTO yc_membership_terms(environment,contract_ref,account_id,basis_kind,basis_ref,policy_version,
                    price_path_ref,contract_months,monthly_yc,authorization_state)
                VALUES ('test',?,?,'QUALIFIED_GIFT',?,'fixture-policy','fixture-price',?,?,?)
                """, target, account, target + "-gift", months, AMOUNT, state);
    }

    private void rewindFirstPeriod(LocalDateTime anchor) {
        LocalDateTime firstEnd = YcMembershipFulfillment.boundary(anchor, 1);
        jdbc.update("UPDATE yc_membership_terms SET activated_at=?, ends_at=? WHERE contract_ref=?",
                anchor, YcMembershipFulfillment.boundary(anchor, 12), contract);
        jdbc.update("""
                UPDATE yc_membership_receipts SET period_start=?, period_end=?, recorded_at=?
                WHERE contract_ref=? AND period_index=0
                """, anchor, firstEnd, anchor, contract);
        jdbc.update("UPDATE yc_lots SET effective_from=?, expires_at=? WHERE account_id=?", anchor, firstEnd, account);
    }

    private int issuances() {
        return jdbc.queryForObject("""
                SELECT COUNT(*) FROM yc_grants WHERE environment='test' AND account_id=? AND source_ref=?
                  AND source_kind='MEMBERSHIP_MONTHLY'
                """, Integer.class, account, contract);
    }

    private long available(String lot) {
        return jdbc.queryForObject("""
                SELECT available_yc FROM yc_lots WHERE environment='test' AND account_id=? AND lot_id=?
                """, Long.class, account, lot);
    }

    private LocalDateTime lotExpiry(String lot) {
        return jdbc.queryForObject("""
                SELECT expires_at FROM yc_lots WHERE environment='test' AND account_id=? AND lot_id=?
                """, LocalDateTime.class, account, lot);
    }
}

package com.studyweave.gateway;

import com.fasterxml.jackson.databind.JsonNode;
import com.studyweave.a0.StudyweaveA0Application;
import com.studyweave.a1.Ulid;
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
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest(classes = StudyweaveA0Application.class, webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"studyweave.gateway-admission.service-key=isolated_gateway_shared_key_1234567890",
                "studyweave.yc-settlement.service-key=isolated_yc_adjudication_key_1234567890",
                "studyweave.yc-issuance.service-key=isolated_yc_fulfillment_key_1234567890"})
@ActiveProfiles({"a1", "gateway-admission", "yc-settlement", "yc-issuance"})
class GatewaySendAdmissionTest {
    private static final String SERVICE_KEY = "isolated_gateway_shared_key_1234567890";
    private static final String BILLING_KEY = "isolated_yc_adjudication_key_1234567890";
    private static final String ISSUE_KEY = "isolated_yc_fulfillment_key_1234567890";
    private static final String DISPATCH = "a".repeat(64);
    private static final String CANONICAL = "b".repeat(64);
    private static final String WIRE = "c".repeat(64);

    @Autowired private TestRestTemplate http;
    @Autowired private JdbcTemplate jdbc;

    private final String run = UUID.randomUUID().toString();
    private final String actor = Ulid.next();

    @Test
    void verifiedMembershipGrantFundsTheExistingGatewayHoldAndFinalCharge() {
        jdbc.update("""
                INSERT INTO a1_users(id,environment,public_id,status,created_at)
                VALUES (?,'local',?,'ACTIVE',UTC_TIMESTAMP(6))
                """, UUID.randomUUID().getMostSignificantBits() & Long.MAX_VALUE, actor);
        jdbc.update("""
                INSERT INTO yc_membership_terms(environment,contract_ref,account_id,basis_kind,basis_ref,policy_version,
                    price_path_ref,contract_months,monthly_yc,authorization_state)
                VALUES ('test',?,?,'VERIFIED_PAYMENT',?,'fixture-membership','standard',1,10,'VERIFIED')
                """, ref("member"), actor, ref("isolated-payment-evidence"));
        var headers = new HttpHeaders();
        String issueUrl = "/internal/billing/yc-memberships/" + ref("member") + "/periods/0";
        headers.setBearerAuth(SERVICE_KEY);
        assertThat(http.postForEntity(issueUrl, new HttpEntity<>(headers), JsonNode.class).getStatusCode().value()).isEqualTo(401);
        headers.setBearerAuth(ISSUE_KEY);
        var issued = http.postForEntity(issueUrl, new HttpEntity<>(headers), JsonNode.class);
        assertThat(issued.getStatusCode().value()).isEqualTo(200);
        String lot = issued.getBody().path("receipt").path("grant_id").asText();
        assertThat(ycAmount(lot, "available_yc")).isEqualTo(10);

        budget("root", "3");
        permit("first", "1", 7, "root");
        ycTerms("first", actor, "standard");
        String digest = stageVerifiedUsage();
        assertThat(ycAmount(lot, "execution_held_yc")).isEqualTo(7);
        authorizeCharge("ok", "VERIFIED_DELIVERY", digest);
        assertThat(finalizeCharge("ok", digest, BILLING_KEY).getStatusCode().value()).isEqualTo(200);
        assertThat(ycAmount(lot, "execution_held_yc")).isZero();
        assertThat(ycAmount(lot, "consumed_yc")).isEqualTo(3);
        assertThat(ycAmount(lot, "available_yc")).isEqualTo(7);
        assertThat(http.postForEntity(issueUrl, new HttpEntity<>(headers), JsonNode.class).getBody()).isEqualTo(issued.getBody());
        assertThat(ycAmount(lot, "available_yc")).isEqualTo(7);
    }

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

        assertThat(post("first", "one", actor, WIRE, "test", "gateway-user-not-service").getStatusCode().value())
                .isEqualTo(401);
        assertThat(post("first", "one", "different-actor", WIRE, "test", SERVICE_KEY).getStatusCode().value())
                .isEqualTo(403);
        assertThat(post("first", "one", actor, CANONICAL, "test", SERVICE_KEY).getStatusCode().value())
                .isEqualTo(403);
        assertThat(post("first", "one", actor, WIRE, "production", SERVICE_KEY).getStatusCode().value())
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

    @Test
    void admissionRequiresARegisteredTariffBeforeTakingAnyHold() {
        budget("root", "5");
        permit("missing-rate", "1", 0, "root");
        permit("wrong-rate", "1", 0, "root");
        jdbc.update("DELETE FROM gateway_send_tariffs WHERE permit_ref=?", ref("missing-rate"));
        jdbc.update("UPDATE gateway_send_tariffs SET normalizer_revision='wrong' WHERE permit_ref=?", ref("wrong-rate"));
        assertThat(claim("missing-rate", "one").getBody().path("decision").asText()).isEqualTo("TARIFF_UNAVAILABLE");
        assertThat(claim("wrong-rate", "two").getBody().path("decision").asText()).isEqualTo("TARIFF_UNAVAILABLE");
        assertThat(held("root")).isZero();
        assertThat(state("missing-rate")).isEqualTo("AUTHORIZED");
    }

    @Test
    void sameUsageEvidenceConcurrentlySettlesOnceAtItsOriginalRateAndPeriod() throws Exception {
        budget("root", "3");
        budget("project", "3");
        permit("first", "1.00000001", 0, "root", "project");
        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        jdbc.update("UPDATE gateway_platform_budgets SET ends_at=UTC_TIMESTAMP(6) WHERE budget_id=?", ref("project"));

        var evidence = usage("first", "one");
        var responses = race(() -> postUsage(evidence), () -> postUsage(evidence));
        assertThat(responses).allSatisfy(response -> {
            assertThat(response.getStatusCode().value()).isEqualTo(200);
            assertThat(response.getBody().path("decision").asText()).isEqualTo("SETTLED");
            assertThat(response.getBody().path("actual_cost").asText()).isEqualTo("0.90000000");
        });
        assertThat(held("root")).isZero();
        assertThat(held("project")).isZero();
        assertThat(amount("root", "settled")).isEqualByComparingTo("0.90");
        assertThat(amount("project", "settled")).isEqualByComparingTo("0.90");
        assertThat(receiptCount("first")).isOne();
    }

    @Test
    void unknownAndConflictingEvidenceKeepTheOriginalHold() {
        budget("root", "3");
        permit("first", "1", 0, "root");
        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        var unknown = usage("first", "one");
        unknown.put("status", "AWAIT_RECONCILIATION");
        unknown.put("issue", "TRUNCATED:INCOMPLETE_RESPONSE");
        unknown.remove("counters");
        assertThat(postUsage(unknown).getStatusCode().value()).isEqualTo(202);
        var repeated = postUsage(unknown);
        assertThat(repeated.getStatusCode().value()).isEqualTo(202);
        assertThat(repeated.getBody().get("actual_cost").isNull()).isTrue();
        assertThat(postUsage(usage("first", "one")).getStatusCode().value()).isEqualTo(409);
        assertThat(postUsage(usage("first", "one")).getStatusCode().value()).isEqualTo(409);
        assertThat(jdbc.queryForObject("SELECT COUNT(*) FROM gateway_usage_conflicts WHERE permit_ref=?",
                Integer.class, ref("first"))).isOne();
        assertThat(held("root")).isEqualByComparingTo("1");
        assertThat(amount("root", "settled")).isZero();
        assertThat(receiptCount("first")).isOne();
    }

    @Test
    void costOverageIsRecordedOnceAndFreezesNewClaims() {
        budget("root", "3");
        permit("first", "0.70", 0, "root");
        permit("next", "0.10", 0, "root");
        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        var evidence = usage("first", "one");
        var result = postUsage(evidence);
        assertThat(result.getStatusCode().value()).isEqualTo(200);
        assertThat(result.getBody().path("decision").asText()).isEqualTo("COST_OVERAGE");
        assertThat(result.getBody().path("actual_cost").asText()).isEqualTo("0.90000000");
        assertThat(postUsage(evidence).getBody()).isEqualTo(result.getBody());
        assertThat(held("root")).isZero();
        assertThat(amount("root", "settled")).isEqualByComparingTo("0.70");
        assertThat(amount("root", "overage")).isEqualByComparingTo("0.20");
        assertThat(claim("next", "two").getStatusCode().value()).isEqualTo(429);
    }

    @Test
    void evidenceCannotSettleUnclaimedWrongOrChangedAuthority() {
        budget("root", "3");
        permit("first", "1", 0, "root");
        assertThat(postUsage(usage("first", "one")).getStatusCode().value()).isEqualTo(403);
        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        assertThat(postUsage(usage("first", "different-attempt")).getStatusCode().value()).isEqualTo(403);
        var fractional = usage("first", "one");
        fractional.put("counters", Map.of("uncached_input", 2.5, "output", 3, "cached_input", 4));
        assertThat(postUsage(fractional).getStatusCode().value()).isEqualTo(400);
        jdbc.update("UPDATE gateway_send_tariffs SET output_rate=0.01 WHERE permit_ref=?", ref("first"));
        assertThat(postUsage(usage("first", "one")).getStatusCode().value()).isEqualTo(202);
        assertThat(held("root")).isEqualByComparingTo("1");
        assertThat(amount("root", "settled")).isZero();
    }

    @Test
    void totalBeyondTheNormalizerLimitRemainsUnsettled() {
        budget("root", "10");
        permit("first", "10", 0, "root");
        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        var tooMany = usage("first", "one");
        tooMany.put("counters", Map.of("uncached_input", 70, "cached_input", 20, "output", 20));
        assertThat(postUsage(tooMany).getStatusCode().value()).isEqualTo(202);
        assertThat(held("root")).isEqualByComparingTo("10");
        assertThat(amount("root", "settled")).isZero();
    }

    @Test
    void failureOnLaterBudgetRollsBackTheEarlierSettlementAndReceipt() {
        budget("a-first", "3");
        budget("z-last", "3");
        permit("first", "1", 0, "a-first", "z-last");
        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        jdbc.update("UPDATE gateway_platform_budgets SET held=0 WHERE budget_id=?", ref("z-last"));
        assertThat(postUsage(usage("first", "one")).getStatusCode().value()).isEqualTo(500);
        assertThat(held("a-first")).isEqualByComparingTo("1");
        assertThat(amount("a-first", "settled")).isZero();
        assertThat(receiptCount("first")).isZero();
        jdbc.update("UPDATE gateway_platform_budgets SET held=1 WHERE budget_id=?", ref("z-last"));
        assertThat(postUsage(usage("first", "one")).getStatusCode().value()).isEqualTo(200);
        assertThat(amount("a-first", "settled")).isEqualByComparingTo("0.90");
    }

    @Test
    void ycReservesEligibleLotsInFefoOrderAndKeepsUserChargePending() {
        wallet(actor);
        budget("root", "10");
        permit("first", "1", 15, "root");
        ycTerms("first", actor, "standard");
        lot(actor, "early", "lot-early", "LOCAL_MODEL", "standard", 3, 10, false);
        lot(actor, "a-grant", "lot-z", "LOCAL_MODEL", "standard", 4, 20, false);
        lot(actor, "b-grant", "lot-a", "LOCAL_MODEL", "standard", 5, 20, false);
        lot(actor, "never", "lot-never", "LOCAL_MODEL", "standard", 6, null, false);
        lot(actor, "expired", "lot-expired", "LOCAL_MODEL", "standard", 50, -1500, false);
        lot(actor, "future", "lot-future", "LOCAL_MODEL", "standard", 50, 50, true);
        lot(actor, "other-scope", "lot-tool", "LOCAL_TOOL", "standard", 50, 1, false);
        lot(actor, "protected", "lot-protected", "LOCAL_MODEL", "protected", 50, 1, false);
        wallet(ref("another-account"));
        lot(ref("another-account"), "other-account", "lot-other", "LOCAL_MODEL", "standard", 50, 1, false);

        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        assertThat(claim("first", "replay").getStatusCode().value()).isEqualTo(409);
        assertThat(jdbc.queryForList("""
                SELECT CONCAT(lot_id,':',held_yc) FROM yc_execution_allocations
                WHERE execution_id=? ORDER BY ordinal
                """, String.class, ref("execution-first"))).containsExactly(
                "lot-early:3", "lot-z:4", "lot-a:5", "lot-never:3");
        assertThat(journaled("first")).isEqualTo(15);
        assertThat(ycAmount("lot-never", "available_yc")).isEqualTo(3);
        for (String untouched : new String[]{"lot-expired", "lot-future", "lot-tool", "lot-protected"}) {
            assertThat(ycAmount(untouched, "execution_held_yc")).isZero();
        }
        assertThat(held("root")).isEqualByComparingTo("1");

        var platformReceipt = postUsage(usage("first", "one"));
        assertThat(platformReceipt.getBody().path("decision").asText()).isEqualTo("SETTLED");
        assertThat(platformReceipt.getBody().path("user_charge_state").asText()).isEqualTo("HELD");
        assertThat(held("root")).isZero();
        assertThat(ycAmount("lot-early", "execution_held_yc")).isEqualTo(3);
        assertThat(ycAmount("lot-early", "consumed_yc")).isZero();
        assertThat(postUsage(usage("first", "one")).getBody()).isEqualTo(platformReceipt.getBody());
        assertThat(journaled("first")).isEqualTo(15);
    }

    @Test
    void differentPermitsCannotOverdrawTheSameYcWallet() throws Exception {
        wallet(actor);
        lot(actor, "grant", "wallet-lot", "LOCAL_MODEL", "standard", 5, null, false);
        budget("root", "10");
        permit("a", "1", 4, "root");
        permit("b", "1", 4, "root");
        ycTerms("a", actor, "standard");
        ycTerms("b", actor, "standard");

        var responses = race(() -> claim("a", "one"), () -> claim("b", "two"));
        assertThat(responses).extracting(response -> response.getStatusCode().value()).containsExactlyInAnyOrder(200, 429);
        assertThat(responses).extracting(response -> response.getBody().path("decision").asText())
                .containsExactlyInAnyOrder("SEND_STARTED", "INSUFFICIENT_YC");
        assertThat(journaled("a") + journaled("b")).isEqualTo(4);
        assertThat(ycAmount("wallet-lot", "available_yc")).isEqualTo(1);
        assertThat(held("root")).isEqualByComparingTo("1");
    }

    @Test
    void lastBudgetDenialRollsBackYcWalletAllocationsAndJournal() {
        wallet(actor);
        lot(actor, "grant", "wallet-lot", "LOCAL_MODEL", "standard", 5, null, false);
        budget("a-first", "10");
        budget("z-last", "0.50");
        permit("first", "1", 4, "a-first", "z-last");
        ycTerms("first", actor, "standard");
        assertThat(claim("first", "one").getBody().path("decision").asText()).isEqualTo("INSUFFICIENT_PLATFORM_BUDGET");
        assertThat(ycAmount("wallet-lot", "available_yc")).isEqualTo(5);
        assertThat(ycAmount("wallet-lot", "execution_held_yc")).isZero();
        assertThat(journaled("first")).isZero();
        assertThat(jdbc.queryForObject("SELECT COUNT(*) FROM yc_execution_reservations WHERE execution_id=?",
                Integer.class, ref("execution-first"))).isZero();
        assertThat(held("a-first")).isZero();
        assertThat(state("first")).isEqualTo("AUTHORIZED");
    }

    @Test
    void protectedPathDoesNotBorrowOrdinaryCreditAndUnknownDoesNotRelease() {
        wallet(actor);
        lot(actor, "normal", "wallet-normal", "LOCAL_MODEL", "standard", 10, null, false);
        lot(actor, "protected", "wallet-protected", "LOCAL_MODEL", "protected", 4, null, false);
        budget("root", "10");
        permit("too-large", "1", 5, "root");
        permit("first", "1", 4, "root");
        ycTerms("too-large", actor, "protected");
        ycTerms("first", actor, "protected");
        assertThat(claim("too-large", "one").getBody().path("decision").asText()).isEqualTo("INSUFFICIENT_YC");
        assertThat(journaled("too-large")).isZero();
        assertThat(claim("first", "two").getStatusCode().value()).isEqualTo(200);
        var evidence = usage("first", "two");
        evidence.put("status", "AWAIT_RECONCILIATION");
        evidence.put("issue", "TRUNCATED:INCOMPLETE_RESPONSE");
        evidence.remove("counters");
        var receipt = postUsage(evidence);
        assertThat(receipt.getStatusCode().value()).isEqualTo(202);
        assertThat(receipt.getBody().path("user_charge_state").asText()).isEqualTo("HELD");
        assertThat(ycAmount("wallet-protected", "execution_held_yc")).isEqualTo(4);
        assertThat(ycAmount("wallet-normal", "available_yc")).isEqualTo(10);
        assertThat(held("root")).isEqualByComparingTo("1");
    }

    @Test
    void invalidYcAccountOrNonconservingGrantCannotAuthorizeSending() {
        wallet(actor);
        String other = ref("other");
        wallet(other);
        lot(actor, "grant", "wallet-lot", "LOCAL_MODEL", "standard", 5, null, false);
        budget("root", "10");
        permit("other", "1", 1, "root");
        permit("drift", "1", 1, "root");
        ycTerms("other", other, "standard");
        ycTerms("drift", actor, "standard");
        jdbc.update("UPDATE yc_grants SET issued_yc=6 WHERE account_id=? AND grant_id='grant'", actor);
        assertThat(claim("other", "one").getBody().path("decision").asText()).isEqualTo("YC_AUTHORITY_UNAVAILABLE");
        assertThat(claim("drift", "two").getBody().path("decision").asText()).isEqualTo("YC_AUTHORITY_UNAVAILABLE");
        assertThat(held("root")).isZero();
        assertThat(ycAmount("wallet-lot", "available_yc")).isEqualTo(5);
    }

    @Test
    void adjudicatedChargeUsesOriginalOrdinalsAndRoundsOnce() throws Exception {
        prepareCharge(6);
        String digest = stageVerifiedUsage();
        assertThat(finalizeCharge("decision", digest, BILLING_KEY).getStatusCode().value()).isEqualTo(202);
        authorizeCharge("decision", "VERIFIED_DELIVERY", digest);
        assertThat(finalizeCharge("decision", digest, SERVICE_KEY).getStatusCode().value()).isEqualTo(401);
        assertThat(finalizeCharge("decision", "d".repeat(64), BILLING_KEY).getStatusCode().value()).isEqualTo(409);

        var responses = race(() -> finalizeCharge("decision", digest, BILLING_KEY),
                () -> finalizeCharge("decision", digest, BILLING_KEY));
        assertThat(responses).extracting(response -> response.getStatusCode().value()).containsExactly(200, 200);
        assertThat(responses.getFirst().getBody()).isEqualTo(responses.getLast().getBody());
        JsonNode receipt = responses.getFirst().getBody().path("receipt");
        assertThat(receipt.path("base_yc").asText()).isEqualTo("3");
        assertThat(receipt.path("charged_yc").asText()).isEqualTo("3");
        assertThat(receipt.path("returned_yc").asText()).isEqualTo("3");
        assertThat(ycAmount("lot-z-early", "consumed_yc")).isEqualTo(2);
        assertThat(ycAmount("lot-a-never", "consumed_yc")).isEqualTo(1);
        assertThat(ycAmount("lot-a-never", "available_yc")).isEqualTo(7);
        assertThat(ycAmount("lot-a-never", "execution_held_yc")).isZero();
        assertThat(journaled("first", "EXECUTION_DEBIT")).isEqualTo(3);
        assertThat(journaled("first", "RELEASE_AVAILABLE")).isEqualTo(3);
        assertThat(finalizeCharge("other-decision", digest, BILLING_KEY).getStatusCode().value()).isEqualTo(409);

        JsonNode meteringReplay = postUsage(usage("first", "one")).getBody();
        assertThat(meteringReplay.path("user_charge_state").asText()).isEqualTo("SETTLED");
        assertThat(meteringReplay.path("user_charged_yc").asText()).isEqualTo("3");
        assertThat(meteringReplay.path("user_quality_outcome").asText()).isEqualTo("VERIFIED_DELIVERY");
        assertThat(amount("root", "settled")).isEqualByComparingTo("0.90");
    }

    @Test
    void chargeCapAppliesEvenWhenPlatformCostExceededItsOwnReserve() {
        wallet(actor);
        lot(actor, "only", "lot", "LOCAL_MODEL", "standard", 10, null, false);
        budget("root", "3");
        permit("first", "0.70", 1, "root");
        ycTerms("first", actor, "standard");
        String digest = stageVerifiedUsage();
        authorizeCharge("decision", "VERIFIED_DELIVERY", digest);
        JsonNode receipt = finalizeCharge("decision", digest, BILLING_KEY).getBody().path("receipt");
        assertThat(receipt.path("base_yc").asText()).isEqualTo("3");
        assertThat(receipt.path("cap_waived_yc").asText()).isEqualTo("2");
        assertThat(receipt.path("charged_yc").asText()).isEqualTo("1");
        assertThat(amount("root", "overage")).isEqualByComparingTo("0.20");
    }

    @Test
    void qualityWaiverExpiresTheUnusedPortionOfTheOriginalFiniteLot() throws Exception {
        prepareCharge(6);
        jdbc.update("""
                UPDATE yc_lots SET expires_at=UTC_TIMESTAMP(6)+INTERVAL 5 SECOND
                WHERE account_id=? AND lot_id='lot-z-early'
                """, actor);
        String digest = stageVerifiedUsage();
        authorizeCharge("decision", "PLATFORM_NO_USABLE_RESULT", digest);
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(7);
        while (Boolean.FALSE.equals(jdbc.queryForObject("""
                SELECT original_expiry<=UTC_TIMESTAMP(6) FROM yc_execution_allocations
                WHERE execution_id=? AND ordinal=1
                """, Boolean.class, ref("execution-first")))) {
            if (System.nanoTime() >= deadline) throw new AssertionError("Isolated lot did not expire");
            Thread.sleep(50);
        }
        JsonNode result = finalizeCharge("decision", digest, BILLING_KEY).getBody();
        assertThat(result.path("outcome").asText()).isEqualTo("SETTLED");
        JsonNode receipt = result.path("receipt");
        assertThat(receipt.path("charged_yc").asText()).isEqualTo("0");
        assertThat(receipt.path("quality_waived_yc").asText()).isEqualTo("3");
        assertThat(receipt.path("expired_yc").asText()).isEqualTo("2");
        assertThat(receipt.path("returned_yc").asText()).isEqualTo("4");
        assertThat(ycAmount("lot-z-early", "expired_yc")).isEqualTo(2);
        assertThat(ycAmount("lot-z-early", "consumed_yc")).isZero();
        assertThat(journaled("first", "RELEASE_EXPIRED")).isEqualTo(2);
        assertThat(postUsage(usage("first", "one")).getBody().path("user_quality_outcome").asText())
                .isEqualTo("PLATFORM_NO_USABLE_RESULT");
    }

    @Test
    void conflictingPlatformEvidenceOrChangedUserRatesKeepsTheOriginalHold() {
        prepareCharge(6);
        String digest = stageVerifiedUsage();
        authorizeCharge("decision", "VERIFIED_DELIVERY", digest);
        jdbc.update("UPDATE yc_charge_quotes SET output_micro_yc=500000 WHERE permit_ref=?", ref("first"));
        assertThat(finalizeCharge("decision", digest, BILLING_KEY).getStatusCode().value()).isEqualTo(409);
        jdbc.update("UPDATE yc_charge_quotes SET output_micro_yc=600000 WHERE permit_ref=?", ref("first"));
        var conflicting = usage("first", "one");
        conflicting.put("provider_response_ref", "other-reply");
        assertThat(postUsage(conflicting).getStatusCode().value()).isEqualTo(409);
        assertThat(finalizeCharge("decision", digest, BILLING_KEY).getStatusCode().value()).isEqualTo(409);
        assertThat(journaled("first", "EXECUTION_DEBIT")).isZero();
        assertThat(ycAmount("lot-z-early", "execution_held_yc")).isEqualTo(2);
    }

    @Test
    void failedLaterLotRollsBackDebitJournalAndReceipt() {
        prepareCharge(6);
        String digest = stageVerifiedUsage();
        authorizeCharge("decision", "VERIFIED_DELIVERY", digest);
        jdbc.update("""
                UPDATE yc_lots SET execution_held_yc=execution_held_yc-1,available_yc=available_yc+1
                WHERE account_id=? AND lot_id='lot-a-never'
                """, actor);
        assertThat(finalizeCharge("decision", digest, BILLING_KEY).getStatusCode().value()).isEqualTo(500);
        assertThat(ycAmount("lot-z-early", "execution_held_yc")).isEqualTo(2);
        assertThat(ycAmount("lot-z-early", "consumed_yc")).isZero();
        assertThat(journaled("first", "EXECUTION_DEBIT")).isZero();
        assertThat(jdbc.queryForObject("SELECT COUNT(*) FROM yc_charge_receipts WHERE execution_id=?",
                Integer.class, ref("execution-first"))).isZero();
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
                """, ref(id), ref("execution-" + id), actor, DISPATCH, CANONICAL, WIRE, new BigDecimal(max), yc);
        jdbc.update("""
                INSERT INTO gateway_send_tariffs
                  (environment,permit_ref,rate_version,provider_model,normalizer_revision,cache_read_mode,max_counter,
                   input_rate,cache_rate,output_rate)
                VALUES ('test',?,'tariff-test','fixture-model','normalized-v1','REQUIRED_COUNT',100,0.10,0.025,0.20)
                """, ref(id));
        for (String budget : budgets) {
            jdbc.update("INSERT INTO gateway_permit_budgets VALUES ('test',?,?)", ref(id), ref(budget));
        }
    }

    private ResponseEntity<JsonNode> claim(String id, String attempt) {
        return post(id, attempt, actor, WIRE, "test", SERVICE_KEY);
    }

    private ResponseEntity<JsonNode> post(String id, String attempt, String actor, String wire, String env, String key) {
        var headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.setBearerAuth(key);
        var body = Map.of("environment", env, "execution_id", ref("execution-" + id), "attempt_id", ref(attempt),
                "actor_id", actor, "dispatch_sha256", DISPATCH, "canonical_payload_sha256", CANONICAL,
                "wire_payload_sha256", wire, "provider_model", "fixture-model", "normalizer_revision", "normalized-v1");
        return http.postForEntity("/internal/model-dispatch/permits/" + ref(id) + "/claim",
                new HttpEntity<>(body, headers), JsonNode.class);
    }

    private Map<String, Object> usage(String id, String attempt) {
        var body = new HashMap<String, Object>();
        body.putAll(Map.of("environment", "test", "permit_ref", ref(id), "attempt_id", ref(attempt),
                "execution_id", ref("execution-" + id), "actor_id", actor, "dispatch_sha256", DISPATCH,
                "canonical_payload_sha256", CANONICAL, "wire_payload_sha256", WIRE));
        body.putAll(Map.of("status", "USAGE_RECORDED", "provider_request_ref", "provider-request",
                "provider_response_ref", "fixture-reply", "provider_model", "fixture-model",
                "normalizer_revision", "normalized-v1", "finish_reason", "stop",
                "counters", Map.of("uncached_input", 2, "cached_input", 4, "output", 3, "reasoning_in_output", 2)));
        return body;
    }

    private ResponseEntity<JsonNode> postUsage(Map<String, Object> body) {
        var headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.setBearerAuth(SERVICE_KEY);
        return http.postForEntity("/internal/billing/usage-evidence", new HttpEntity<>(body, headers), JsonNode.class);
    }

    private BigDecimal amount(String id, String column) {
        assertThat(column).isIn("settled", "overage");
        return jdbc.queryForObject("SELECT " + column + " FROM gateway_platform_budgets WHERE environment='test' AND budget_id=?",
                BigDecimal.class, ref(id));
    }

    private int receiptCount(String id) {
        return jdbc.queryForObject("SELECT COUNT(*) FROM gateway_usage_receipts WHERE environment='test' AND permit_ref=?",
                Integer.class, ref(id));
    }

    private void wallet(String account) {
        jdbc.update("INSERT INTO yc_wallets VALUES ('test',?,'ACTIVE')", account);
    }

    private void ycTerms(String permit, String account, String path) {
        jdbc.update("""
                INSERT INTO yc_execution_terms(environment,permit_ref,account_id,authorization_ref,consumer_kind,
                    scope_key,price_path_ref,starts_at,expires_at,state)
                VALUES ('test',?,?,?,'STUDENT_LEARNING','LOCAL_MODEL',?,UTC_TIMESTAMP(6)-INTERVAL 1 HOUR,
                    UTC_TIMESTAMP(6)+INTERVAL 10 MINUTE,'AUTHORIZED')
                """, ref(permit), account, ref("terms-" + permit), path);
        jdbc.update("""
                INSERT INTO yc_charge_quotes(environment,permit_ref,price_path_ref,rate_version,billing_rule,
                    input_micro_yc,cache_micro_yc,output_micro_yc)
                VALUES ('test',?,?,'fixture-yc-rate-r1','UNADJUSTED_TEXT_R1',400000,50000,600000)
                """, ref(permit), path);
    }

    private void lot(String account, String grant, String lot, String scope, String path, long amount,
                     Integer minutesAfterTomorrow, boolean future) {
        jdbc.update("""
                INSERT INTO yc_grants(environment,account_id,grant_id,obligation_ref,source_ref,source_kind,
                    issued_yc,scope_key,price_path_ref)
                VALUES ('test',?,?,?,?,'TOKEN_PACK_PURCHASE',?,?,?)
                """, account, grant, ref("obligation-" + grant), ref("fixture-order-" + grant), amount, scope, path);
        jdbc.update("""
                INSERT INTO yc_lots(environment,account_id,lot_id,grant_id,effective_from,expires_at,state,face_yc,available_yc)
                VALUES ('test',?,?,?,IF(?,UTC_DATE()+INTERVAL 1 DAY,UTC_DATE()-INTERVAL 2 DAY),
                    TIMESTAMPADD(MINUTE,?,UTC_DATE()+INTERVAL 1 DAY),'ACTIVE',?,?)
                """, account, lot, grant, future, minutesAfterTomorrow, amount, amount);
    }

    private long ycAmount(String lot, String column) {
        assertThat(column).isIn("available_yc", "execution_held_yc", "consumed_yc", "expired_yc");
        return jdbc.queryForObject("SELECT " + column + " FROM yc_lots WHERE environment='test' AND account_id=? AND lot_id=?",
                Long.class, actor, lot);
    }

    private long journaled(String id) {
        return journaled(id, "EXECUTION_HOLD");
    }

    private long journaled(String id, String kind) {
        return jdbc.queryForObject("""
                SELECT COALESCE(SUM(amount_yc),0) FROM yc_execution_entries
                WHERE environment='test' AND execution_id=? AND entry_kind=?
                """, Long.class, ref("execution-" + id), kind);
    }

    private void prepareCharge(long maximum) {
        wallet(actor);
        lot(actor, "early", "lot-z-early", "LOCAL_MODEL", "standard", 2, 30, false);
        lot(actor, "late", "lot-a-never", "LOCAL_MODEL", "standard", 8, null, false);
        budget("root", "3");
        permit("first", "1", maximum, "root");
        ycTerms("first", actor, "standard");
    }

    private String stageVerifiedUsage() {
        assertThat(claim("first", "one").getStatusCode().value()).isEqualTo(200);
        var usage = postUsage(usage("first", "one"));
        assertThat(usage.getStatusCode().value()).isEqualTo(200);
        assertThat(usage.getBody().path("user_charge_state").asText()).isEqualTo("HELD");
        return jdbc.queryForObject("SELECT evidence_sha256 FROM gateway_usage_receipts WHERE permit_ref=?",
                String.class, ref("first"));
    }

    private void authorizeCharge(String id, String quality, String usageDigest) {
        jdbc.update("""
                INSERT INTO yc_charge_decisions(environment,execution_id,decision_ref,usage_sha256,quote_sha256,
                    quality_ref,quality_outcome,starts_at,expires_at,state)
                SELECT 'test',?,?,?,?,?,?,UTC_TIMESTAMP(6)-INTERVAL 1 SECOND,UTC_TIMESTAMP(6)+INTERVAL 1 HOUR,'AUTHORIZED'
                """, ref("execution-first"), ref(id), usageDigest,
                jdbc.queryForObject("SELECT claimed_sha256 FROM yc_charge_quotes WHERE permit_ref=?", String.class, ref("first")),
                ref("quality-evidence"), quality);
    }

    private ResponseEntity<JsonNode> finalizeCharge(String id, String digest, String bearer) {
        var headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.setBearerAuth(bearer);
        return http.postForEntity("/internal/billing/yc-settlements/" + ref("first"),
                new HttpEntity<>(Map.of("decision_ref", ref(id), "usage_sha256", digest), headers), JsonNode.class);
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

package com.studyweave.gateway;

import com.fasterxml.jackson.databind.JsonNode;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

import java.math.BigDecimal;
import java.util.Objects;
import java.util.Set;

/** Charges platform costs once for a bound attempt. It does not issue or deduct YC. */
@Service
@Profile("a1 & gateway-admission")
public class GatewayUsageSettlement {
    public enum Decision {
        INVALID_EVIDENCE, UNAUTHORIZED_EVIDENCE, EVIDENCE_CONFLICT, AWAIT_RECONCILIATION, SETTLED, COST_OVERAGE
    }

    public record Evidence(String environment, String permitRef, String attemptId, String executionId, String actorId,
                           String dispatchSha256, String canonicalPayloadSha256, String wirePayloadSha256,
                           String status, String providerRequestRef, String providerResponseRef, String providerModel,
                           String normalizerRevision, String finishReason, String issue, JsonNode counters) {
        boolean valid() {
            return claim().valid() && GatewaySendAdmission.reference(permitRef)
                    && ("USAGE_RECORDED".equals(status) || "AWAIT_RECONCILIATION".equals(status))
                    && optionalRef(providerRequestRef) && optionalRef(providerResponseRef)
                    && (finishReason == null || finishReason.matches("[a-z_]{1,32}"))
                    && (issue == null || issue.matches("[A-Z_]{1,31}(:[A-Z_]{1,32})?"));
        }

        GatewaySendAdmission.Claim claim() {
            return new GatewaySendAdmission.Claim(environment, executionId, attemptId, actorId,
                    dispatchSha256, canonicalPayloadSha256, wirePayloadSha256, providerModel, normalizerRevision);
        }
    }

    public record Receipt(Decision decision, String permitRef, String attemptId, String currency, String actualCost,
                          String userChargeState, String userChargedYc, String userQualityOutcome) {
        static Receipt denied(Decision decision) {
            return new Receipt(decision, null, null, null, null, null, null, null);
        }
    }

    private record Permit(String executionId, String actorId, String dispatchSha256, String canonicalSha256,
                          String wireSha256, String attemptId, BigDecimal reserved, String currency, long maxYc) {
        boolean matches(Evidence evidence) {
            return attemptId.equals(evidence.attemptId()) && executionId.equals(evidence.executionId())
                    && actorId.equals(evidence.actorId()) && dispatchSha256.equals(evidence.dispatchSha256())
                    && canonicalSha256.equals(evidence.canonicalPayloadSha256())
                    && wireSha256.equals(evidence.wirePayloadSha256());
        }
    }

    private record Saved(String digest, Decision state, BigDecimal cost) { }
    private record UserCharge(String state, String charged, String quality) { }

    private record Counters(Long input, Long cached, Long output, Long reasoning) {
        private static final Set<String> FIELDS = Set.of("uncached_input", "cached_input", "output", "reasoning_in_output");
        private static final Counters ABSENT = new Counters(null, null, null, null);

        static Counters read(JsonNode raw) {
            if (raw == null || raw.isNull()) return ABSENT;
            if (!raw.isObject() || !FIELDS.containsAll(raw.propertyStream().map(java.util.Map.Entry::getKey).toList())) {
                throw new IllegalArgumentException("Unregistered text counters");
            }
            Long input = number(raw.get("uncached_input"));
            Long cached = number(raw.get("cached_input"));
            Long output = number(raw.get("output"));
            Long reasoning = number(raw.get("reasoning_in_output"));
            if (input == null || output == null || (reasoning != null && reasoning > output)) {
                throw new IllegalArgumentException("Incomplete or inconsistent text counters");
            }
            return new Counters(input, cached, output, reasoning);
        }

        private static Long number(JsonNode counter) {
            if (counter == null || counter.isNull()) return null;
            if (!counter.isIntegralNumber() || !counter.canConvertToLong()
                    || counter.longValue() < 0 || counter.longValue() > 1_000_000_000L) {
                throw new IllegalArgumentException("Invalid integer counter");
            }
            return counter.longValue();
        }

        boolean fits(GatewayTextTariff tariff) {
            return input != null && output != null && input + (cached == null ? 0 : cached) + output <= tariff.maxCounter()
                    && (("REQUIRED_COUNT".equals(tariff.cacheReadMode())) == (cached != null));
        }

        BigDecimal cost(GatewayTextTariff tariff) {
            BigDecimal total = tariff.inputRate().multiply(BigDecimal.valueOf(input))
                    .add(tariff.outputRate().multiply(BigDecimal.valueOf(output)));
            return cached == null ? total : total.add(tariff.cacheRate().multiply(BigDecimal.valueOf(cached)));
        }
    }

    private final JdbcTemplate jdbc;
    private final TransactionTemplate transaction;

    GatewayUsageSettlement(JdbcTemplate jdbc, PlatformTransactionManager manager) {
        this.jdbc = jdbc;
        transaction = new TransactionTemplate(manager);
        transaction.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
    }

    public Receipt record(Evidence evidence) {
        if (evidence == null || !evidence.valid()) return Receipt.denied(Decision.INVALID_EVIDENCE);
        Counters counters;
        try {
            counters = Counters.read(evidence.counters());
        } catch (IllegalArgumentException invalid) {
            return Receipt.denied(Decision.INVALID_EVIDENCE);
        }
        return Objects.requireNonNull(transaction.execute(status -> recordEvidence(evidence, counters)));
    }

    private Receipt recordEvidence(Evidence evidence, Counters counters) {
        String permitRef = evidence.permitRef();
        Permit permit = jdbc.query("""
                SELECT execution_id,actor_id,dispatch_sha256,canonical_payload_sha256,wire_payload_sha256,
                       attempt_id,max_cost,currency,max_yc
                FROM gateway_send_permits WHERE environment='test' AND permit_ref=? AND state='SEND_STARTED' FOR UPDATE
                """, (rs, row) -> new Permit(rs.getString(1), rs.getString(2), rs.getString(3), rs.getString(4),
                rs.getString(5), rs.getString(6), rs.getBigDecimal(7), rs.getString(8), rs.getLong(9)),
                permitRef).stream().findFirst().orElse(null);
        if (permit == null || !permit.matches(evidence)) return Receipt.denied(Decision.UNAUTHORIZED_EVIDENCE);
        UserCharge user = userCharge(permitRef, permit);

        String digest = GatewayTextTariff.digest(evidence.status(), evidence.providerRequestRef(),
                evidence.providerResponseRef(), evidence.providerModel(), evidence.normalizerRevision(),
                evidence.finishReason(), evidence.issue(), counters.input(), counters.cached(), counters.output(),
                counters.reasoning());
        Saved previous = jdbc.query("""
                SELECT evidence_sha256,state,actual_cost FROM gateway_usage_receipts
                WHERE environment='test' AND permit_ref=?
                """, (rs, row) -> new Saved(rs.getString(1), Decision.valueOf(rs.getString(2)), rs.getBigDecimal(3)),
                permitRef).stream().findFirst().orElse(null);
        if (previous != null) {
            if (previous.digest().equals(digest)) return receipt(evidence, permit, user, previous.state(), previous.cost());
            jdbc.update("""
                    INSERT INTO gateway_usage_conflicts(environment,permit_ref,evidence_sha256,observed_at)
                    VALUES ('test',?,?,UTC_TIMESTAMP(6))
                    ON DUPLICATE KEY UPDATE observed_at=observed_at
                    """, permitRef, digest);
            return Receipt.denied(Decision.EVIDENCE_CONFLICT);
        }
        if ("SETTLED".equals(user.state())) throw new IllegalStateException("Missing usage for original YC settlement");

        GatewayTextTariff tariff = GatewayTextTariff.lock(jdbc, permitRef);
        var budgets = jdbc.queryForList("""
                SELECT budget_id FROM gateway_permit_budgets WHERE environment='test' AND permit_ref=?
                ORDER BY budget_id FOR UPDATE
                """, String.class, permitRef);
        boolean verified = tariff != null && !budgets.isEmpty()
                && tariff.fingerprint(permit.reserved(), permit.currency(), budgets).equals(tariff.claimedSha256())
                && tariff.providerModel().equals(evidence.providerModel())
                && tariff.normalizerRevision().equals(evidence.normalizerRevision())
                && "USAGE_RECORDED".equals(evidence.status()) && evidence.providerResponseRef() != null
                && evidence.finishReason() != null && Set.of("stop", "length", "content_filter").contains(evidence.finishReason())
                && evidence.issue() == null && counters.fits(tariff);

        BigDecimal cost = verified ? counters.cost(tariff) : null;
        BigDecimal overage = verified ? cost.subtract(permit.reserved()).max(BigDecimal.ZERO) : null;
        Decision state = Decision.AWAIT_RECONCILIATION;
        if (verified) {
            boolean exceeded = overage.signum() > 0;
            state = exceeded ? Decision.COST_OVERAGE : Decision.SETTLED;
            for (String budget : budgets) {
                if (jdbc.update("""
                        UPDATE gateway_platform_budgets
                        SET held=held-?,settled=settled+?,overage=overage+?,state=IF(?,'FROZEN',state)
                        WHERE environment='test' AND budget_id=? AND currency=? AND held>=?
                        """, permit.reserved(), cost.min(permit.reserved()), overage, exceeded,
                        budget, permit.currency(), permit.reserved()) != 1) {
                    throw new IllegalStateException("Gateway budget hold is unavailable for settlement");
                }
            }
        }
        jdbc.update("""
                INSERT INTO gateway_usage_receipts
                  (environment,permit_ref,attempt_id,evidence_sha256,state,provider_request_ref,provider_response_ref,
                   finish_reason,evidence_issue,normalizer_revision,input_tokens,cache_tokens,output_tokens,reasoning_tokens,
                   rate_version,currency,actual_cost,overage,recorded_at)
                VALUES ('test',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,UTC_TIMESTAMP(6))
                """, permitRef, evidence.attemptId(), digest, state.name(), evidence.providerRequestRef(),
                evidence.providerResponseRef(), evidence.finishReason(), evidence.issue(), evidence.normalizerRevision(),
                counters.input(), counters.cached(), counters.output(), counters.reasoning(), verified ? tariff.version() : null,
                permit.currency(), cost, overage);
        return receipt(evidence, permit, user, state, cost);
    }

    private static Receipt receipt(Evidence evidence, Permit permit, UserCharge user, Decision state, BigDecimal cost) {
        return new Receipt(state, evidence.permitRef(), evidence.attemptId(), permit.currency(),
                cost == null ? null : cost.toPlainString(), user.state(), user.charged(), user.quality());
    }

    private UserCharge userCharge(String permitRef, Permit permit) {
        if (permit.maxYc() == 0) return new UserCharge("NOT_REQUIRED", null, null);
        UserCharge user = jdbc.query("""
                SELECT r.state,c.charged_yc,c.quality_outcome FROM yc_execution_reservations r
                LEFT JOIN yc_charge_receipts c ON c.environment=r.environment AND c.execution_id=r.execution_id
                WHERE r.environment='test' AND r.permit_ref=? AND r.execution_id=? AND r.account_id=? AND r.maximum_yc=?
                """, (rs, row) -> new UserCharge(rs.getString(1), rs.getString(2), rs.getString(3)),
                permitRef, permit.executionId(), permit.actorId(), permit.maxYc()).stream().findFirst().orElse(null);
        if (user == null || ("SETTLED".equals(user.state()) != (user.charged() != null && user.quality() != null))) {
            throw new IllegalStateException("YC reservation or original receipt is inconsistent");
        }
        return user;
    }

    private static boolean optionalRef(String value) {
        return value == null || GatewaySendAdmission.reference(value);
    }
}

package com.studyweave.gateway;

import com.studyweave.yc.YcExecutionLedger;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

import java.math.BigDecimal;
import java.util.Objects;
import java.util.regex.Pattern;

/** Owns the MySQL transaction that turns an isolated, pre-authorized permit into one send. */
@Service
@Profile("a1 & gateway-admission")
public class GatewaySendAdmission {
    private static final String ENVIRONMENT = "test";
    private static final Pattern REFERENCE = Pattern.compile("[A-Za-z0-9._:-]{1,128}");
    private static final Pattern MODEL_ID = Pattern.compile("[A-Za-z0-9._:/-]{1,128}");
    private static final Pattern SHA256 = Pattern.compile("[0-9a-f]{64}");

    public record Claim(String environment, String executionId, String attemptId, String actorId,
                        String dispatchSha256, String canonicalPayloadSha256, String wirePayloadSha256,
                        String providerModel, String normalizerRevision) {
        boolean valid() {
            return ENVIRONMENT.equals(environment) && reference(executionId) && reference(attemptId)
                    && reference(actorId) && digest(dispatchSha256)
                    && digest(canonicalPayloadSha256) && digest(wirePayloadSha256)
                    && providerModel != null && MODEL_ID.matcher(providerModel).matches() && reference(normalizerRevision);
        }
    }

    public enum Outcome {
        SEND_STARTED, INVALID_ATTEMPT, UNAUTHORIZED_ATTEMPT, IDEMPOTENCY_CONFLICT, EXPIRED_AUTHORIZATION,
        ALREADY_CONSUMED, INSUFFICIENT_PLATFORM_BUDGET, INSUFFICIENT_YC, YC_AUTHORITY_UNAVAILABLE, TARIFF_UNAVAILABLE
    }

    private record Permit(String executionId, String actorId, String dispatchSha256, String canonicalPayloadSha256,
                          String wirePayloadSha256, String currency, BigDecimal maxCost, long maxYc,
                          String state, boolean current) {
        boolean matches(Claim claim) {
            return executionId.equals(claim.executionId()) && actorId.equals(claim.actorId())
                    && dispatchSha256.equals(claim.dispatchSha256())
                    && canonicalPayloadSha256.equals(claim.canonicalPayloadSha256())
                    && wirePayloadSha256.equals(claim.wirePayloadSha256());
        }
    }

    private final JdbcTemplate jdbc;
    private final YcExecutionLedger yc;
    private final TransactionTemplate transaction;

    GatewaySendAdmission(JdbcTemplate jdbc, YcExecutionLedger yc, PlatformTransactionManager manager) {
        this.jdbc = jdbc;
        this.yc = yc;
        transaction = new TransactionTemplate(manager);
        transaction.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
    }

    public Outcome claim(String permitRef, Claim claim) {
        if (!reference(permitRef) || claim == null || !claim.valid()) return Outcome.INVALID_ATTEMPT;
        try {
            return Objects.requireNonNull(transaction.execute(status -> {
                Outcome outcome = authorizeAndReserve(permitRef, claim);
                if (outcome != Outcome.SEND_STARTED) status.setRollbackOnly();
                return outcome;
            }));
        } catch (DuplicateKeyException duplicateAttempt) {
            return Outcome.ALREADY_CONSUMED;
        }
    }

    private Outcome authorizeAndReserve(String permitRef, Claim claim) {
        Permit permit = jdbc.query("""
                SELECT execution_id, actor_id, dispatch_sha256, canonical_payload_sha256, wire_payload_sha256,
                       currency, max_cost, max_yc, state, expires_at > UTC_TIMESTAMP(6) AS is_current
                FROM gateway_send_permits WHERE environment=? AND permit_ref=? FOR UPDATE
                """, (rs, row) -> new Permit(rs.getString(1), rs.getString(2), rs.getString(3), rs.getString(4),
                rs.getString(5), rs.getString(6), rs.getBigDecimal(7), rs.getLong(8), rs.getString(9),
                rs.getBoolean(10)), ENVIRONMENT, permitRef).stream().findFirst().orElse(null);
        if (permit == null || !permit.actorId().equals(claim.actorId())) return Outcome.UNAUTHORIZED_ATTEMPT;
        if ("SEND_STARTED".equals(permit.state())) {
            return permit.matches(claim) ? Outcome.ALREADY_CONSUMED : Outcome.IDEMPOTENCY_CONFLICT;
        }
        if (!"AUTHORIZED".equals(permit.state()) || !permit.matches(claim)) return Outcome.UNAUTHORIZED_ATTEMPT;
        if (!permit.current()) return Outcome.EXPIRED_AUTHORIZATION;
        GatewayTextTariff tariff = GatewayTextTariff.lock(jdbc, permitRef);
        if (tariff == null || tariff.claimedSha256() != null || !tariff.providerModel().equals(claim.providerModel())
                || !tariff.normalizerRevision().equals(claim.normalizerRevision())) return Outcome.TARIFF_UNAVAILABLE;

        var budgets = jdbc.queryForList("""
                SELECT budget_id FROM gateway_permit_budgets WHERE environment=? AND permit_ref=?
                ORDER BY budget_id FOR UPDATE
                """, String.class, ENVIRONMENT, permitRef);
        if (budgets.isEmpty()) return Outcome.INSUFFICIENT_PLATFORM_BUDGET;
        if (permit.maxYc() > 0) {
            var outcome = yc.reserve(permitRef, permit.executionId(), permit.actorId(), permit.maxYc());
            if (outcome == YcExecutionLedger.Outcome.INSUFFICIENT) return Outcome.INSUFFICIENT_YC;
            if (outcome != YcExecutionLedger.Outcome.HELD) return Outcome.YC_AUTHORITY_UNAVAILABLE;
        }
        for (String budget : budgets) {
            int reserved = jdbc.update("""
                    UPDATE gateway_platform_budgets SET held=held+?
                    WHERE environment=? AND budget_id=? AND currency=? AND state='ACTIVE'
                      AND starts_at<=UTC_TIMESTAMP(6) AND (ends_at IS NULL OR ends_at>UTC_TIMESTAMP(6))
                      AND ?<=cap-held-settled
                    """, permit.maxCost(), ENVIRONMENT, budget, permit.currency(), permit.maxCost());
            if (reserved != 1) return Outcome.INSUFFICIENT_PLATFORM_BUDGET;
        }

        int started = jdbc.update("""
                UPDATE gateway_send_permits SET state='SEND_STARTED', attempt_id=?, send_started_at=UTC_TIMESTAMP(6)
                WHERE environment=? AND permit_ref=? AND state='AUTHORIZED' AND expires_at>UTC_TIMESTAMP(6)
                  AND NOT EXISTS (
                    SELECT 1 FROM gateway_permit_budgets p JOIN gateway_platform_budgets b
                      ON b.environment=p.environment AND b.budget_id=p.budget_id
                    WHERE p.environment=? AND p.permit_ref=? AND b.ends_at<=UTC_TIMESTAMP(6)
                  )
                  AND (max_yc=0 OR EXISTS (
                    SELECT 1 FROM yc_execution_terms t JOIN yc_execution_reservations r
                      ON r.environment=t.environment AND r.permit_ref=t.permit_ref
                      AND r.authorization_ref=t.authorization_ref
                    WHERE t.environment=? AND t.permit_ref=? AND t.state='AUTHORIZED'
                      AND t.starts_at<=UTC_TIMESTAMP(6) AND t.expires_at>UTC_TIMESTAMP(6)
                      AND NOT EXISTS (
                        SELECT 1 FROM yc_execution_allocations a WHERE a.environment=r.environment
                          AND a.execution_id=r.execution_id AND a.original_expiry<=UTC_TIMESTAMP(6)
                      )
                  ))
                """, claim.attemptId(), ENVIRONMENT, permitRef, ENVIRONMENT, permitRef, ENVIRONMENT, permitRef);
        if (started != 1) return Outcome.EXPIRED_AUTHORIZATION;
        jdbc.update("""
                UPDATE gateway_send_tariffs SET claimed_sha256=? WHERE environment=? AND permit_ref=?
                """, tariff.fingerprint(permit.maxCost(), permit.currency(), budgets), ENVIRONMENT, permitRef);
        return Outcome.SEND_STARTED;
    }

    static boolean reference(String value) {
        return value != null && REFERENCE.matcher(value).matches();
    }

    static boolean digest(String value) {
        return value != null && SHA256.matcher(value).matches();
    }
}

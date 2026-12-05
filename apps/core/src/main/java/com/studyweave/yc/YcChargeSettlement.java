package com.studyweave.yc;

import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.interceptor.TransactionAspectSupport;

import java.time.LocalDateTime;
import java.util.Comparator;
import java.util.Objects;

/** Consumes a registered quality decision without giving the metering caller fee authority. */
@Service
@Profile("a1 & gateway-admission & yc-settlement")
public class YcChargeSettlement {
    public enum Outcome { SETTLED, INVALID_REQUEST, NOT_FOUND, AWAIT_ADJUDICATION, CONFLICT }

    public record Request(String decisionRef, String usageSha256) {
        boolean valid() {
            return reference(decisionRef) && usageSha256 != null && usageSha256.matches("[0-9a-f]{64}");
        }
    }

    public record Receipt(String decisionRef, String usageSha256, String qualityOutcome,
                          String baseYc, String capWaivedYc, String qualityWaivedYc, String chargedYc,
                          String returnedYc, String expiredYc, LocalDateTime finalizedAt) { }

    public record Result(Outcome outcome, Receipt receipt) {
        static Result pending(Outcome outcome) {
            return new Result(outcome, null);
        }
    }

    private record Permit(String execution, String account, long maximum) { }
    private record Reservation(String pricePath, String state) { }
    private record Usage(String digest, long input, long cache, long output) { }
    private record Decision(String ref, String usageDigest, String quoteDigest, String qualityRef, String quality) { }
    private record Allocation(int ordinal, String lot, long held, long currentLotHeld, LocalDateTime originalExpiry) { }
    private record Amounts(long base, long cap, long quality, long charged) { }
    private record Remainder(long returned, long expired, LocalDateTime appliedAt) { }

    private final JdbcTemplate jdbc;
    private final YcExecutionLedger ledger;

    YcChargeSettlement(JdbcTemplate jdbc, YcExecutionLedger ledger) {
        this.jdbc = jdbc;
        this.ledger = ledger;
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public Result settle(String permitRef, Request request) {
        if (!reference(permitRef) || request == null || !request.valid()) return Result.pending(Outcome.INVALID_REQUEST);
        Permit permit = jdbc.query("""
                SELECT execution_id,actor_id,max_yc FROM gateway_send_permits
                WHERE environment='test' AND permit_ref=? AND state='SEND_STARTED' AND max_yc>0 FOR UPDATE
                """, (rs, row) -> new Permit(rs.getString(1), rs.getString(2), rs.getLong(3)),
                permitRef).stream().findFirst().orElse(null);
        if (permit == null) return Result.pending(Outcome.NOT_FOUND);
        Reservation reservation = jdbc.query("""
                SELECT price_path_ref,state FROM yc_execution_reservations
                WHERE environment='test' AND permit_ref=? AND execution_id=? AND account_id=? AND maximum_yc=? FOR UPDATE
                """, (rs, row) -> new Reservation(rs.getString(1), rs.getString(2)),
                permitRef, permit.execution(), permit.account(), permit.maximum()).stream().findFirst().orElse(null);
        if (reservation == null) return Result.pending(Outcome.NOT_FOUND);
        Receipt original = receipt(permit.execution());
        if (original != null) {
            return "SETTLED".equals(reservation.state()) && original.decisionRef().equals(request.decisionRef())
                    && original.usageSha256().equals(request.usageSha256())
                    ? new Result(Outcome.SETTLED, original) : Result.pending(Outcome.CONFLICT);
        }
        if (!"HELD".equals(reservation.state())) throw new IllegalStateException("Missing original user charge receipt");

        Usage usage = jdbc.query("""
                SELECT evidence_sha256,input_tokens,COALESCE(cache_tokens,0),output_tokens
                FROM gateway_usage_receipts WHERE environment='test' AND permit_ref=?
                  AND state IN ('SETTLED','COST_OVERAGE') AND input_tokens IS NOT NULL AND output_tokens IS NOT NULL
                """, (rs, row) -> new Usage(rs.getString(1), rs.getLong(2), rs.getLong(3), rs.getLong(4)),
                permitRef).stream().findFirst().orElse(null);
        if (usage == null) return Result.pending(Outcome.AWAIT_ADJUDICATION);
        if (!usage.digest().equals(request.usageSha256())) return Result.pending(Outcome.CONFLICT);
        boolean unresolvedUsageConflict = !jdbc.queryForList("""
                SELECT evidence_sha256 FROM gateway_usage_conflicts WHERE environment='test' AND permit_ref=? LIMIT 1
                """, String.class, permitRef).isEmpty();
        if (unresolvedUsageConflict) return Result.pending(Outcome.CONFLICT);

        var decisions = jdbc.query("""
                SELECT decision_ref,usage_sha256,quote_sha256,quality_ref,quality_outcome FROM yc_charge_decisions
                WHERE environment='test' AND execution_id=? AND state='AUTHORIZED'
                  AND starts_at<=UTC_TIMESTAMP(6) AND expires_at>UTC_TIMESTAMP(6) ORDER BY decision_ref FOR UPDATE
                """, (rs, row) -> new Decision(rs.getString(1), rs.getString(2), rs.getString(3),
                rs.getString(4), rs.getString(5)), permit.execution());
        if (decisions.isEmpty()) return Result.pending(Outcome.AWAIT_ADJUDICATION);
        if (decisions.size() != 1) return Result.pending(Outcome.CONFLICT);
        Decision decision = decisions.getFirst();
        YcChargeQuote quote = YcChargeQuote.lock(jdbc, permitRef);
        if (!decision.ref().equals(request.decisionRef()) || !decision.usageDigest().equals(usage.digest())
                || !reference(decision.qualityRef()) || quote == null || !quote.pricePath().equals(reservation.pricePath())
                || !quote.fingerprint().equals(quote.claimedSha256()) || !quote.fingerprint().equals(decision.quoteDigest())) {
            return Result.pending(Outcome.CONFLICT);
        }

        long base = quote.base(usage.input(), usage.cache(), usage.output());
        long eligible = Math.min(permit.maximum(), base);
        long quality = "PLATFORM_NO_USABLE_RESULT".equals(decision.quality()) ? eligible : 0;
        Amounts amounts = new Amounts(base, base - eligible, quality, eligible - quality);
        Remainder remainder = applyToLots(permit, amounts.charged());
        int closed = jdbc.update("""
                UPDATE yc_execution_reservations SET state='SETTLED'
                WHERE environment='test' AND execution_id=? AND state='HELD'
                  AND EXISTS (
                      SELECT 1 FROM yc_charge_decisions d
                      WHERE d.environment='test' AND d.execution_id=? AND d.decision_ref=? AND d.state='AUTHORIZED'
                        AND d.starts_at<=UTC_TIMESTAMP(6) AND d.expires_at>UTC_TIMESTAMP(6)
                  )
                """, permit.execution(), permit.execution(), decision.ref());
        if (closed != 1) {
            TransactionAspectSupport.currentTransactionStatus().setRollbackOnly();
            return Result.pending(Outcome.AWAIT_ADJUDICATION);
        }
        jdbc.update("""
                INSERT INTO yc_charge_receipts(environment,execution_id,decision_ref,usage_sha256,quote_sha256,quality_outcome,
                    base_yc,cap_waived_yc,quality_waived_yc,charged_yc,returned_yc,expired_yc,finalized_at)
                VALUES ('test',?,?,?,?,?,?,?,?,?,?,?,?)
                """, permit.execution(), decision.ref(), usage.digest(), quote.fingerprint(), decision.quality(),
                amounts.base(), amounts.cap(), amounts.quality(), amounts.charged(), remainder.returned(), remainder.expired(),
                remainder.appliedAt());
        return new Result(Outcome.SETTLED, Objects.requireNonNull(receipt(permit.execution())));
    }

    private Remainder applyToLots(Permit permit, long charged) {
        var wallet = jdbc.queryForList("""
                SELECT state FROM yc_wallets WHERE environment='test' AND account_id=? FOR UPDATE
                """, String.class, permit.account());
        if (wallet.isEmpty() || !ledger.conserved(permit.account())) {
            throw new IllegalStateException("YC wallet conservation check failed");
        }
        var allocations = jdbc.query("""
                SELECT a.ordinal,a.lot_id,a.held_yc,l.execution_held_yc,a.original_expiry
                FROM yc_execution_allocations a JOIN yc_lots l
                  ON l.environment=a.environment AND l.account_id=a.account_id AND l.lot_id=a.lot_id
                WHERE a.environment='test' AND a.account_id=? AND a.execution_id=?
                ORDER BY a.lot_id FOR UPDATE OF l
                """, (rs, row) -> new Allocation(rs.getInt(1), rs.getString(2), rs.getLong(3), rs.getLong(4),
                rs.getObject(5, LocalDateTime.class)), permit.account(), permit.execution());
        long totalHeld = allocations.stream().map(Allocation::held).reduce(0L, Math::addExact);
        if (totalHeld != permit.maximum()) throw new IllegalStateException("YC allocation total does not match hold");

        LocalDateTime now = jdbc.queryForObject("SELECT UTC_TIMESTAMP(6)", LocalDateTime.class);
        long remaining = charged;
        long returned = 0;
        long expired = 0;
        for (Allocation allocation : allocations.stream().sorted(Comparator.comparingInt(Allocation::ordinal)).toList()) {
            assertOpenHolds(permit.account(), allocation);
            long debit = Math.min(remaining, allocation.held());
            long unused = allocation.held() - debit;
            boolean expiredLot = allocation.originalExpiry() != null && !allocation.originalExpiry().isAfter(now);
            long returnedHere = expiredLot ? 0 : unused;
            long expiredHere = expiredLot ? unused : 0;
            if (jdbc.update("""
                    UPDATE yc_lots SET execution_held_yc=execution_held_yc-?,consumed_yc=consumed_yc+?,
                        available_yc=available_yc+?,expired_yc=expired_yc+?
                    WHERE environment='test' AND account_id=? AND lot_id=? AND execution_held_yc>=?
                    """, allocation.held(), debit, returnedHere, expiredHere, permit.account(),
                    allocation.lot(), allocation.held()) != 1) throw new IllegalStateException("YC lot changed during settlement");
            entry(permit.execution(), allocation.ordinal(), "EXECUTION_DEBIT", debit);
            entry(permit.execution(), allocation.ordinal(), "RELEASE_AVAILABLE", returnedHere);
            entry(permit.execution(), allocation.ordinal(), "RELEASE_EXPIRED", expiredHere);
            remaining -= debit;
            returned += returnedHere;
            expired += expiredHere;
        }
        if (remaining != 0 || charged + returned + expired != permit.maximum()) {
            throw new IllegalStateException("YC settlement does not conserve the original reservation");
        }
        return new Remainder(returned, expired, now);
    }

    private void assertOpenHolds(String account, Allocation allocation) {
        Long open = jdbc.queryForObject("""
                SELECT COALESCE(SUM(a.held_yc),0) FROM yc_execution_allocations a
                JOIN yc_execution_reservations r ON r.environment=a.environment AND r.execution_id=a.execution_id
                WHERE a.environment='test' AND a.account_id=? AND a.lot_id=? AND r.state='HELD'
                """, Long.class, account, allocation.lot());
        if (!Objects.equals(open, allocation.currentLotHeld())) {
            throw new IllegalStateException("YC lot hold does not match open allocations");
        }
    }

    private void entry(String execution, int ordinal, String kind, long amount) {
        if (amount == 0) return;
        jdbc.update("""
                INSERT INTO yc_execution_entries(environment,execution_id,ordinal,entry_kind,amount_yc,recorded_at)
                VALUES ('test',?,?,?,?,UTC_TIMESTAMP(6))
                """, execution, ordinal, kind, amount);
    }

    private Receipt receipt(String execution) {
        return jdbc.query("""
                SELECT decision_ref,usage_sha256,quality_outcome,base_yc,cap_waived_yc,quality_waived_yc,charged_yc,
                       returned_yc,expired_yc,finalized_at
                FROM yc_charge_receipts WHERE environment='test' AND execution_id=?
                """, (rs, row) -> new Receipt(rs.getString(1), rs.getString(2), rs.getString(3), rs.getString(4),
                rs.getString(5), rs.getString(6), rs.getString(7), rs.getString(8), rs.getString(9),
                rs.getObject(10, LocalDateTime.class)), execution).stream().findFirst().orElse(null);
    }

    static boolean reference(String value) {
        return value != null && value.matches("[A-Za-z0-9._:-]{1,128}");
    }
}

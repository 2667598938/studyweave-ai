package com.studyweave.yc;

import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Comparator;

/** Single Core wallet authority for execution holds. The caller owns the send transaction. */
@Service
@Profile("a1 & gateway-admission")
public class YcExecutionLedger {
    public enum Outcome { HELD, INSUFFICIENT, AUTHORITY_UNAVAILABLE }

    private record Terms(String account, String authorizationRef, String scope, String pricePath) { }

    private record Lot(String id, String grant, LocalDateTime startsAt, LocalDateTime expiresAt, long available) { }

    private record Allocation(Lot lot, long amount) { }

    private static final Comparator<Lot> FEFO = Comparator
            .comparing(Lot::expiresAt, Comparator.nullsLast(Comparator.naturalOrder()))
            .thenComparing(Lot::grant).thenComparing(Lot::id);

    private final JdbcTemplate jdbc;

    YcExecutionLedger(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Transactional(propagation = Propagation.MANDATORY)
    public Outcome reserve(String permitRef, String executionId, String actorId, long maximum) {
        if (maximum <= 0) throw new IllegalArgumentException("YC reservation requires a positive authorized maximum");
        Terms terms = jdbc.query("""
                SELECT account_id,authorization_ref,scope_key,price_path_ref FROM yc_execution_terms
                WHERE environment='test' AND permit_ref=? AND account_id=? AND state='AUTHORIZED'
                  AND starts_at<=UTC_TIMESTAMP(6) AND expires_at>UTC_TIMESTAMP(6) FOR UPDATE
                """, (rs, row) -> new Terms(rs.getString(1), rs.getString(2), rs.getString(3), rs.getString(4)),
                permitRef, actorId).stream().findFirst().orElse(null);
        if (terms == null) return Outcome.AUTHORITY_UNAVAILABLE;
        YcChargeQuote quote = YcChargeQuote.lock(jdbc, permitRef);
        if (quote == null || !quote.pricePath().equals(terms.pricePath()) || quote.claimedSha256() != null) {
            return Outcome.AUTHORITY_UNAVAILABLE;
        }

        // Every wallet mutation locks the same account row before touching lots.
        var wallet = jdbc.queryForList("""
                SELECT state FROM yc_wallets WHERE environment='test' AND account_id=? FOR UPDATE
                """, String.class, terms.account());
        if (!wallet.contains("ACTIVE") || !conserved(terms.account())) return Outcome.AUTHORITY_UNAVAILABLE;

        // Physical locks use stable lot IDs. Allocation order is computed from verified expiries afterwards.
        var lots = jdbc.query("""
                SELECT l.lot_id,l.grant_id,l.effective_from,l.expires_at,l.available_yc
                FROM yc_lots l JOIN yc_grants g
                  ON g.environment=l.environment AND g.account_id=l.account_id AND g.grant_id=l.grant_id
                WHERE l.environment='test' AND l.account_id=? AND l.state='ACTIVE' AND l.available_yc>0
                  AND g.scope_key=? AND g.price_path_ref=?
                ORDER BY l.lot_id FOR UPDATE OF l
                """, (rs, row) -> new Lot(rs.getString(1), rs.getString(2), rs.getObject(3, LocalDateTime.class),
                rs.getObject(4, LocalDateTime.class), rs.getLong(5)), terms.account(), terms.scope(), terms.pricePath());
        LocalDateTime now = jdbc.queryForObject("SELECT UTC_TIMESTAMP(6)", LocalDateTime.class);
        var eligible = lots.stream().filter(lot -> !lot.startsAt().isAfter(now)
                && (lot.expiresAt() == null || lot.expiresAt().isAfter(now))).sorted(FEFO).toList();
        var allocations = new ArrayList<Allocation>();
        long remaining = maximum;
        for (Lot lot : eligible) {
            long amount = Math.min(lot.available(), remaining);
            allocations.add(new Allocation(lot, amount));
            remaining -= amount;
            if (remaining == 0) break;
        }
        if (remaining != 0) return Outcome.INSUFFICIENT;

        jdbc.update("""
                INSERT INTO yc_execution_reservations(environment,execution_id,account_id,permit_ref,authorization_ref,
                    scope_key,price_path_ref,maximum_yc,state,held_at)
                VALUES ('test',?,?,?,?,?,?,?,'HELD',UTC_TIMESTAMP(6))
                """, executionId, terms.account(), permitRef, terms.authorizationRef(), terms.scope(), terms.pricePath(), maximum);
        int ordinal = 0;
        for (Allocation allocation : allocations) {
            Lot lot = allocation.lot();
            long amount = allocation.amount();
            int affected = jdbc.update("""
                    UPDATE yc_lots SET available_yc=available_yc-?, execution_held_yc=execution_held_yc+?
                    WHERE environment='test' AND account_id=? AND lot_id=? AND state='ACTIVE' AND available_yc>=?
                    """, amount, amount, terms.account(), lot.id(), amount);
            if (affected != 1) throw new IllegalStateException("YC lot changed while reserving execution");
            jdbc.update("""
                    INSERT INTO yc_execution_allocations(environment,execution_id,ordinal,account_id,lot_id,held_yc,original_expiry)
                    VALUES ('test',?,?,?,?,?,?)
                    """, executionId, ++ordinal, terms.account(), lot.id(), amount, lot.expiresAt());
            jdbc.update("""
                    INSERT INTO yc_execution_entries(environment,execution_id,ordinal,entry_kind,amount_yc,recorded_at)
                    VALUES ('test',?,?,'EXECUTION_HOLD',?,UTC_TIMESTAMP(6))
                    """, executionId, ordinal, amount);
        }
        jdbc.update("""
                UPDATE yc_charge_quotes SET claimed_sha256=? WHERE environment='test' AND permit_ref=?
                """, quote.fingerprint(), permitRef);
        return Outcome.HELD;
    }

    boolean conserved(String account) {
        return jdbc.queryForList("""
                SELECT g.grant_id FROM yc_grants g LEFT JOIN yc_lots l
                  ON l.environment=g.environment AND l.account_id=g.account_id AND l.grant_id=g.grant_id
                WHERE g.environment='test' AND g.account_id=? GROUP BY g.grant_id,g.issued_yc
                HAVING COALESCE(SUM(l.face_yc),0)<>g.issued_yc LIMIT 1
                """, String.class, account).isEmpty();
    }
}

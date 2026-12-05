package com.studyweave.yc;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.regex.Pattern;

@Service
@Profile("a1 & yc-issuance")
public class YcMembershipFulfillment {
    private static final ZoneId BILLING_ZONE = ZoneId.of("Asia/Shanghai");
    private static final Pattern CONTRACT_REF = Pattern.compile("[A-Za-z0-9._:-]{1,96}");

    public enum Outcome { ISSUED, RESOLUTION_REQUIRED, NOT_DUE, AUTHORITY_UNAVAILABLE, NOT_FOUND, INVALID_PERIOD }

    public record Receipt(String obligationRef, String grantId, String policyVersion, String pricePathRef,
                          String committedYc, Instant periodStart, Instant periodEnd, Instant recordedAt) {}
    public record Result(Outcome outcome, Receipt receipt) {
        Result(Outcome outcome) {
            this(outcome, null);
        }
    }

    private record Terms(String account, String state, String policyVersion, String pricePath, int months,
                         long monthlyYc, LocalDateTime activation, LocalDateTime contractEnd) {}

    private final JdbcTemplate jdbc;
    private final String identityEnvironment;

    YcMembershipFulfillment(JdbcTemplate jdbc, @Value("${studyweave.a1.environment:local}") String identityEnvironment) {
        this.jdbc = jdbc;
        this.identityEnvironment = identityEnvironment;
    }

    @Transactional
    public Result fulfill(String contractRef, int periodIndex) {
        if (!CONTRACT_REF.matcher(contractRef).matches() || periodIndex < 0 || periodIndex > 11) {
            return new Result(Outcome.INVALID_PERIOD);
        }
        var subject = jdbc.queryForList("""
                SELECT account_id FROM yc_membership_terms WHERE environment='test' AND contract_ref=?
                """, String.class, contractRef).stream().findFirst();
        if (subject.isEmpty()) return new Result(Outcome.NOT_FOUND);

        // Account closure also locks this row. Account, contract, then wallet is the fulfillment lock order.
        String account = subject.get();
        var status = jdbc.queryForList("""
                SELECT status FROM a1_users
                WHERE environment=? AND public_id=? AND BINARY public_id=BINARY ? FOR UPDATE
                """, String.class, identityEnvironment, account, account);
        Terms terms = jdbc.query("""
                SELECT account_id,authorization_state,policy_version,price_path_ref,contract_months,monthly_yc,
                       activated_at,ends_at
                FROM yc_membership_terms WHERE environment='test' AND contract_ref=? FOR UPDATE
                """, (rs, row) -> new Terms(rs.getString(1), rs.getString(2), rs.getString(3), rs.getString(4),
                rs.getInt(5), rs.getLong(6), rs.getObject(7, LocalDateTime.class),
                rs.getObject(8, LocalDateTime.class)), contractRef).stream().findFirst().orElse(null);
        if (terms == null || !account.equals(terms.account())) return new Result(Outcome.AUTHORITY_UNAVAILABLE);
        Result prior = receipt(contractRef, periodIndex);
        if (prior != null) return prior;
        if (periodIndex >= terms.months()) return new Result(Outcome.INVALID_PERIOD);
        if (!"VERIFIED".equals(terms.state()) || !status.contains("ACTIVE")) {
            return new Result(Outcome.AUTHORITY_UNAVAILABLE);
        }

        String obligation = "member:" + contractRef + ":BASE:" + periodIndex;
        if (terms.activation() == null) {
            if (periodIndex != 0) return new Result(Outcome.NOT_DUE);
            LocalDateTime now = now();
            var overlap = jdbc.queryForList("""
                    SELECT contract_ref FROM yc_membership_terms
                    WHERE environment='test' AND account_id=? AND ends_at>? LIMIT 1 FOR UPDATE
                    """, String.class, account, now);
            if (!overlap.isEmpty()) return new Result(Outcome.AUTHORITY_UNAVAILABLE);
            jdbc.update("""
                    INSERT INTO yc_wallets(environment,account_id,state) VALUES ('test',?,'ACTIVE')
                    ON DUPLICATE KEY UPDATE state=yc_wallets.state
                    """, account);
            LocalDateTime activation = now();
            jdbc.update("""
                    UPDATE yc_membership_terms SET activated_at=?,ends_at=?
                    WHERE environment='test' AND contract_ref=?
                    """, activation, boundary(activation, terms.months()), contractRef);
            return issue(contractRef, periodIndex, terms, obligation, activation, boundary(activation, 1), activation);
        }

        Result first = receipt(contractRef, 0);
        if (first == null || first.outcome() != Outcome.ISSUED
                || !first.receipt().periodStart().equals(utc(terms.activation()))
                || !first.receipt().policyVersion().equals(terms.policyVersion())
                || !first.receipt().pricePathRef().equals(terms.pricePath())
                || !first.receipt().committedYc().equals(Long.toString(terms.monthlyYc()))
                || !boundary(terms.activation(), terms.months()).equals(terms.contractEnd())) {
            return new Result(Outcome.AUTHORITY_UNAVAILABLE);
        }
        LocalDateTime start = boundary(terms.activation(), periodIndex);
        LocalDateTime end = boundary(terms.activation(), periodIndex + 1);
        LocalDateTime now = now();
        if (now.isBefore(start)) return new Result(Outcome.NOT_DUE);
        if (now.isBefore(end)) {
            var wallet = jdbc.queryForList("""
                    SELECT state FROM yc_wallets WHERE environment='test' AND account_id=? FOR UPDATE
                    """, String.class, account);
            if (wallet.isEmpty()) return new Result(Outcome.AUTHORITY_UNAVAILABLE);
            now = now();
            if (now.isBefore(end)) return issue(contractRef, periodIndex, terms, obligation, start, end, now);
        }
        return record(contractRef, periodIndex, terms, Outcome.RESOLUTION_REQUIRED, obligation, null, start, end, now);
    }

    private Result issue(String contractRef, int index, Terms terms, String obligation,
                         LocalDateTime start, LocalDateTime end, LocalDateTime recorded) {
        // Same transaction as the activation or existing period lock and the original receipt.
        jdbc.update("""
                INSERT INTO yc_grants(environment,account_id,grant_id,obligation_ref,source_ref,source_kind,
                                      issued_yc,scope_key,price_path_ref)
                VALUES ('test',?,?,?,?,'MEMBERSHIP_MONTHLY',?,'LOCAL_MODEL',?)
                """, terms.account(), obligation, obligation, contractRef, terms.monthlyYc(), terms.pricePath());
        jdbc.update("""
                INSERT INTO yc_lots(environment,account_id,lot_id,grant_id,effective_from,expires_at,state,
                                    face_yc,available_yc)
                VALUES ('test',?,?,?,?,?,'ACTIVE',?,?)
                """, terms.account(), obligation, obligation, start, end, terms.monthlyYc(), terms.monthlyYc());
        return record(contractRef, index, terms, Outcome.ISSUED, obligation, obligation, start, end, recorded);
    }

    private Result record(String contractRef, int index, Terms terms, Outcome outcome, String obligation,
                          String grant, LocalDateTime start, LocalDateTime end, LocalDateTime recorded) {
        jdbc.update("""
                INSERT INTO yc_membership_receipts(environment,contract_ref,period_index,account_id,outcome,obligation_ref,
                    grant_id,policy_version,price_path_ref,committed_yc,period_start,period_end,recorded_at)
                VALUES ('test',?,?,?,?,?,?,?,?,?,?,?,?)
                """, contractRef, index, terms.account(), outcome.name(), obligation, grant, terms.policyVersion(),
                terms.pricePath(), terms.monthlyYc(), start, end, recorded);
        return new Result(outcome, new Receipt(obligation, grant, terms.policyVersion(), terms.pricePath(),
                Long.toString(terms.monthlyYc()), utc(start), utc(end), utc(recorded)));
    }

    private Result receipt(String contractRef, int index) {
        return jdbc.query("""
                SELECT outcome,obligation_ref,grant_id,policy_version,price_path_ref,committed_yc,
                       period_start,period_end,recorded_at
                FROM yc_membership_receipts WHERE environment='test' AND contract_ref=? AND period_index=? FOR UPDATE
                """, (rs, row) -> new Result(Outcome.valueOf(rs.getString(1)),
                new Receipt(rs.getString(2), rs.getString(3), rs.getString(4), rs.getString(5),
                        Long.toString(rs.getLong(6)), utc(rs.getObject(7, LocalDateTime.class)),
                        utc(rs.getObject(8, LocalDateTime.class)), utc(rs.getObject(9, LocalDateTime.class)))),
                contractRef, index).stream().findFirst().orElse(null);
    }

    private LocalDateTime now() {
        return jdbc.queryForObject("SELECT UTC_TIMESTAMP(6)", LocalDateTime.class);
    }

    static LocalDateTime boundary(LocalDateTime activationUtc, int month) {
        return activationUtc.atOffset(ZoneOffset.UTC).atZoneSameInstant(BILLING_ZONE).plusMonths(month)
                .withZoneSameInstant(ZoneOffset.UTC).toLocalDateTime();
    }

    private static Instant utc(LocalDateTime dateTime) {
        return dateTime.toInstant(ZoneOffset.UTC);
    }
}

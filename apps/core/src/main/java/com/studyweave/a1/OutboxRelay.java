package com.studyweave.a1;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;

/**
 * Outbox → projection relay with version discipline (A1R9-17/18/19).
 *
 * The relay is pull-based: {@link #drainOnce(int)} is called by the caller
 * (tests now, a scheduler later). No background thread is started, because
 * self-scheduling would be an activation decision that is not granted yet.
 *
 * Per delivery, the version is compared with the highest applied version:
 *
 *   version <= applied            -> OLD. Nothing is applied, nothing is written
 *                                    to the inbox; a stale event can never
 *                                    resurrect a revoked state (A1R9-19).
 *   version == applied + 1        -> NEXT. Projected, inbox row and state row
 *                                    advance together in one transaction (A1R9-17).
 *   version >  applied + 1        -> GAP. The event is NOT applied; a row is
 *                                    written to a1_projection_gap instead, so the
 *                                    missing event is reconciled against the
 *                                    authoritative table rather than guessed
 *                                    (A1R9-18).
 *
 * Idempotency still comes from the database: inbox PK is (consumer, event_key)
 * and the insert is INSERT IGNORE.
 */
@Service
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
public class OutboxRelay {

    public static final String CONSUMER = "local-projection";

    public enum Outcome { PROJECTED, OLD, GAP }

    public record Result(int projected, int old, int gap) {
        public int total() {
            return projected + old + gap;
        }
    }

    private final JdbcTemplate jdbc;
    private final String environment;

    public OutboxRelay(JdbcTemplate jdbc,
                       @Value("${studyweave.a1.environment:local}") String environment) {
        this.jdbc = jdbc;
        this.environment = environment;
    }

    @Transactional
    public int drainOnce(int limit) {
        return drain(limit).projected();
    }

    /** Classify and apply pending events; the counts are the evidence. */
    @Transactional
    public Result drain(int limit) {
        List<Map<String, Object>> pending = jdbc.queryForList("""
                SELECT o.event_key, o.aggregate_type, o.aggregate_id,
                       o.aggregate_version, o.payload
                FROM a1_outbox o
                LEFT JOIN a1_inbox i
                  ON i.consumer = ? AND i.event_key = o.event_key
                WHERE o.environment = ? AND i.event_key IS NULL
                ORDER BY o.event_id
                LIMIT ?
                """, CONSUMER, environment, limit);

        int projected = 0;
        int old = 0;
        int gap = 0;
        Instant now = Instant.now();

        for (Map<String, Object> row : pending) {
            String eventKey = String.valueOf(row.get("event_key"));
            String aggregateType = String.valueOf(row.get("aggregate_type"));
            String aggregateId = String.valueOf(row.get("aggregate_id"));
            long version = ((Number) row.get("aggregate_version")).longValue();
            String payload = String.valueOf(row.get("payload"));

            long applied = appliedVersion(aggregateType, aggregateId);

            if (version <= applied) {
                // OLD: record that we saw it, but apply nothing.
                markInbox(eventKey, payload, now);
                old++;
                continue;
            }
            if (version > applied + 1) {
                // GAP: refuse to apply; leave the gap visible for reconciliation.
                recordGap(aggregateType, aggregateId, applied + 1, version, eventKey, now);
                gap++;
                continue;
            }

            // NEXT: apply atomically with the inbox row.
            if (markInbox(eventKey, payload, now)) {
                touchState(aggregateType, aggregateId, version, now);
                projected++;
            }
        }
        return new Result(projected, old, gap);
    }

    private long appliedVersion(String aggregateType, String aggregateId) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT applied_version FROM a1_projection_state
                WHERE consumer = ? AND aggregate_type = ? AND aggregate_id = ?
                """, CONSUMER, aggregateType, aggregateId);
        if (rows.isEmpty()) {
            return 0L;
        }
        return ((Number) rows.get(0).get("applied_version")).longValue();
    }

    private boolean markInbox(String eventKey, String payload, Instant now) {
        int inserted = jdbc.update("""
                INSERT IGNORE INTO a1_inbox
                  (consumer, event_key, payload_digest, processed_at)
                VALUES (?,?,?,?)
                """, CONSUMER, eventKey, sha256(payload), toDb(now));
        return inserted == 1;
    }

    private void touchState(String aggregateType, String aggregateId, long version, Instant now) {
        jdbc.update("""
                INSERT INTO a1_projection_state
                  (consumer, aggregate_type, aggregate_id, applied_version, updated_at)
                VALUES (?,?,?,?,?)
                ON DUPLICATE KEY UPDATE applied_version = VALUES(applied_version),
                                        updated_at = VALUES(updated_at)
                """, CONSUMER, aggregateType, aggregateId, version, toDb(now));
    }

    private void recordGap(String aggregateType, String aggregateId, long expected,
                           long received, String eventKey, Instant now) {
        jdbc.update("""
                INSERT IGNORE INTO a1_projection_gap
                  (consumer, aggregate_type, aggregate_id, expected_version,
                   received_version, event_key, detected_at)
                VALUES (?,?,?,?,?,?,?)
                """, CONSUMER, aggregateType, aggregateId, expected, received, eventKey, toDb(now));
    }

    private static LocalDateTime toDb(Instant instant) {
        return LocalDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static String sha256(String input) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(md.digest(input.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 unavailable", e);
        }
    }
}

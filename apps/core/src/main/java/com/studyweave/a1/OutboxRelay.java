package com.studyweave.a1;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.HexFormat;
import java.util.List;

/** Pull-based, environment-scoped relay. A cursor advances only with its inbox evidence. */
@Service
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
public class OutboxRelay {

    public static final String CONSUMER = "local-projection";
    private static final BigInteger MAX_VERSION = BigInteger.ONE.shiftLeft(64).subtract(BigInteger.ONE);

    public enum Outcome { PROJECTED, OLD, GAP, CONFLICT }

    public record Result(int projected, int old, int gap, int conflict) {
        public int total() {
            return projected + old + gap + conflict;
        }
    }

    private record Event(String key, String type, String id, BigInteger version, String digest,
                         String legacyDigest, BigInteger snapshotVersion, String snapshotState) {
    }

    private record DigestEvidence(String key, String payload, String storedDigest) {
    }

    private final JdbcTemplate jdbc;
    private final String environment;

    public OutboxRelay(JdbcTemplate jdbc,
                       @Value("${studyweave.a1.environment:local}") String environment) {
        if (environment.isBlank() || !environment.equals(environment.strip())) {
            throw new IllegalArgumentException("a nonempty projection environment is required");
        }
        this.jdbc = jdbc;
        this.environment = environment;
    }

    @Transactional
    public int drainOnce(int limit) {
        return drain(limit).projected();
    }

    @Transactional
    public Result drain(int limit) {
        if (limit < 0) throw new IllegalArgumentException("limit must be nonnegative");
        if (limit == 0) return new Result(0, 0, 0, 0);
        lockScope();
        List<Event> pending = jdbc.query("""
                SELECT o.event_key, o.aggregate_type, o.aggregate_id, o.aggregate_version, o.payload,
                       i.payload_digest AS legacy_digest,
                       COALESCE(s.projection_event_version, u.projection_event_version, 0) AS snapshot_version,
                       COALESCE(s.state, u.status) AS snapshot_state
                FROM a1_outbox o
                LEFT JOIN a1_inbox i
                  ON i.environment = o.environment AND i.consumer = ? AND i.event_key = o.event_key
                LEFT JOIN a1_projection_gap g
                  ON g.environment = o.environment AND g.consumer = ? AND g.event_key = o.event_key
                  AND g.resolved_at IS NULL
                LEFT JOIN a1_projection_state p
                  ON p.environment = o.environment AND p.consumer = ?
                  AND p.aggregate_type = o.aggregate_type AND p.aggregate_id = o.aggregate_id
                LEFT JOIN a1_auth_sessions s
                  ON o.aggregate_type = 'SESSION' AND s.environment = ? AND s.id = o.aggregate_id
                  AND BINARY s.environment = BINARY o.environment
                LEFT JOIN a1_users u
                  ON o.aggregate_type = 'USER' AND u.environment = ? AND u.public_id = o.aggregate_id
                  AND BINARY u.environment = BINARY o.environment
                WHERE o.environment = ? AND (i.event_key IS NULL OR i.outcome = 'LEGACY')
                  AND (g.event_key IS NULL
                    OR o.aggregate_version <= CAST(COALESCE(p.applied_version, 0) AS DECIMAL(20, 0)) + 1
                    OR o.aggregate_version <= COALESCE(s.projection_event_version, u.projection_event_version, 0))
                ORDER BY o.event_id
                LIMIT ?
                """, (row, number) -> new Event(row.getString("event_key"), row.getString("aggregate_type"),
                row.getString("aggregate_id"), readVersion(row.getString("aggregate_version")),
                sha256(row.getString("payload")), row.getString("legacy_digest"),
                readVersion(row.getString("snapshot_version")), row.getString("snapshot_state")),
                CONSUMER, CONSUMER, CONSUMER, environment, environment, environment, limit);

        int projected = 0;
        int old = 0;
        int gap = 0;
        int conflict = 0;
        LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
        for (Event event : pending) {
            switch (apply(event, now)) {
                case PROJECTED -> projected++;
                case OLD -> old++;
                case GAP -> gap++;
                case CONFLICT -> conflict++;
            }
        }
        return new Result(projected, old, gap, conflict);
    }

    private Outcome apply(Event event, LocalDateTime now) {
        if (event.legacyDigest() != null && !event.legacyDigest().equals(event.digest())) {
            recordConflict(event.key(), event.legacyDigest(), event.digest(), now);
            markInbox(event, "CONFLICT", now);
            return Outcome.CONFLICT;
        }

        BigInteger applied = appliedVersion(event);
        if (event.version().compareTo(applied) <= 0) {
            markInbox(event, "OLD", now);
            closeGap(event, "COVERED", now);
            return Outcome.OLD;
        }
        BigInteger expected = applied.add(BigInteger.ONE);
        if (event.version().equals(expected)) {
            advance(event, applied, event.version(), "EVENT", null, now);
            markInbox(event, "APPLIED", now);
            closeGap(event, "CONTIGUOUS", now);
            return Outcome.PROJECTED;
        }

        recordGap(event, expected, now);
        if (event.snapshotVersion().compareTo(event.version()) >= 0) {
            advance(event, applied, event.snapshotVersion(), "AUTHORITY_SNAPSHOT", event.snapshotState(), now);
            markInbox(event, "SNAPSHOT_COVERED", now);
            closeGap(event, "AUTHORITY_SNAPSHOT", now);
            return Outcome.PROJECTED;
        }
        return Outcome.GAP;
    }

    /** Per-environment serialization keeps inbox, gap and cursor changes in one batch transaction. */
    private void lockScope() {
        jdbc.update("""
                INSERT INTO a1_projection_relay_lock (environment, consumer) VALUES (?,?)
                ON DUPLICATE KEY UPDATE consumer = a1_projection_relay_lock.consumer
                """, environment, CONSUMER);
    }

    /** Compare retained payload evidence within the same scope. */
    @Transactional
    public int auditConflicts() {
        lockScope();
        List<DigestEvidence> rows = jdbc.query("""
                SELECT o.event_key, o.payload, i.payload_digest
                FROM a1_outbox o
                JOIN a1_inbox i
                  ON i.environment = o.environment AND i.consumer = ? AND i.event_key = o.event_key
                WHERE o.environment = ?
                """, (row, number) -> new DigestEvidence(row.getString("event_key"),
                row.getString("payload"), row.getString("payload_digest")), CONSUMER, environment);

        int conflicts = 0;
        LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
        for (DigestEvidence row : rows) {
            String incoming = sha256(row.payload());
            if (!row.storedDigest().equals(incoming)) {
                conflicts += recordConflict(row.key(), row.storedDigest(), incoming, now);
            }
        }
        return conflicts;
    }

    private BigInteger appliedVersion(Event event) {
        return jdbc.query("""
                SELECT applied_version FROM a1_projection_state
                WHERE environment = ? AND consumer = ? AND aggregate_type = ? AND aggregate_id = ?
                """, (row, number) -> readVersion(row.getString("applied_version")),
                environment, CONSUMER, event.type(), event.id()).stream().findFirst().orElse(BigInteger.ZERO);
    }

    private void advance(Event event, BigInteger applied, BigInteger target, String source,
                         String snapshotState, LocalDateTime now) {
        if (applied.signum() == 0) {
            jdbc.update("""
                    INSERT INTO a1_projection_state
                      (environment, consumer, aggregate_type, aggregate_id, applied_version, updated_at, applied_source)
                    VALUES (?,?,?,?,0,?,?)
                    ON DUPLICATE KEY UPDATE applied_version = a1_projection_state.applied_version
                    """, environment, CONSUMER, event.type(), event.id(), now, source);
        }
        BigDecimal next = new BigDecimal(target);
        int advanced = jdbc.update("""
                UPDATE a1_projection_state
                SET applied_version = ?, updated_at = ?, applied_source = ?, snapshot_state = ?
                WHERE environment = ? AND consumer = ? AND aggregate_type = ? AND aggregate_id = ?
                  AND applied_version = ? AND applied_version < ?
                """, next, now, source, snapshotState, environment, CONSUMER, event.type(), event.id(),
                new BigDecimal(applied), next);
        if (advanced != 1) throw new IllegalStateException("projection cursor changed");
    }

    private void markInbox(Event event, String outcome, LocalDateTime now) {
        if (event.legacyDigest() == null) {
            jdbc.update("""
                    INSERT INTO a1_inbox (environment, consumer, event_key, payload_digest, processed_at, outcome)
                    VALUES (?,?,?,?,?,?)
                    """, environment, CONSUMER, event.key(), event.digest(), now, outcome);
            return;
        }
        int changed = jdbc.update("""
                UPDATE a1_inbox SET outcome = ?
                WHERE environment = ? AND consumer = ? AND event_key = ? AND outcome = 'LEGACY'
                """, outcome, environment, CONSUMER, event.key());
        if (changed != 1) throw new IllegalStateException("legacy inbox observation changed");
    }

    private int recordConflict(String key, String stored, String incoming, LocalDateTime now) {
        return jdbc.update("""
                INSERT IGNORE INTO a1_inbox_conflict
                  (environment, consumer, event_key, stored_digest, incoming_digest, detected_at)
                VALUES (?,?,?,?,?,?)
                """, environment, CONSUMER, key, stored, incoming, now);
    }

    private void recordGap(Event event, BigInteger expected, LocalDateTime now) {
        jdbc.update("""
                INSERT INTO a1_projection_gap
                  (environment, consumer, aggregate_type, aggregate_id, expected_version,
                   received_version, event_key, detected_at)
                VALUES (?,?,?,?,?,?,?,?)
                ON DUPLICATE KEY UPDATE expected_version = a1_projection_gap.expected_version
                """, environment, CONSUMER, event.type(), event.id(), new BigDecimal(expected),
                new BigDecimal(event.version()), event.key(), now);
    }

    private void closeGap(Event event, String resolution, LocalDateTime now) {
        jdbc.update("""
                UPDATE a1_projection_gap SET resolved_at = ?, resolution = ?
                WHERE environment = ? AND consumer = ? AND event_key = ? AND resolved_at IS NULL
                """, now, resolution, environment, CONSUMER, event.key());
    }

    private static BigInteger readVersion(String value) {
        BigInteger version = new BigInteger(value);
        if (version.signum() < 0 || version.compareTo(MAX_VERSION) > 0) {
            throw new IllegalArgumentException("event version is outside U64");
        }
        return version;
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

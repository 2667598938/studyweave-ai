package com.studyweave.a1;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;

/**
 * Outbox → inbox relay for the local projection (A1R9-17).
 *
 * The relay is deliberately pull-based: {@link #drainOnce()} is called by the
 * caller (a test now, a scheduler later). No background thread is started,
 * because a self-scheduling consumer would be an activation decision that is
 * not granted yet.
 *
 * Idempotency comes from the database, not from application memory: the inbox
 * primary key is (consumer, event_key) and the insert is INSERT IGNORE, so a
 * duplicate delivery inserts zero rows and is counted as "already processed".
 * That is what makes a crash between insert and acknowledgement safe.
 */
@Service
public class OutboxRelay {

    public static final String CONSUMER = "local-projection";

    private final JdbcTemplate jdbc;
    private final String environment;

    public OutboxRelay(JdbcTemplate jdbc,
                       @org.springframework.beans.factory.annotation.Value(
                               "${studyweave.a1.environment:local}") String environment) {
        this.jdbc = jdbc;
        this.environment = environment;
    }

    /**
     * Project up to {@code limit} undelivered events.
     *
     * @return number of events this call actually projected (0 means nothing new)
     */
    @Transactional
    public int drainOnce(int limit) {
        List<Map<String, Object>> pending = jdbc.queryForList("""
                SELECT o.event_key, o.payload
                FROM a1_outbox o
                LEFT JOIN a1_inbox i
                  ON i.consumer = ? AND i.event_key = o.event_key
                WHERE o.environment = ? AND i.event_key IS NULL
                ORDER BY o.event_id
                LIMIT ?
                """, CONSUMER, environment, limit);

        int projected = 0;
        Instant now = Instant.now();
        for (Map<String, Object> row : pending) {
            String eventKey = String.valueOf(row.get("event_key"));
            String payload = String.valueOf(row.get("payload"));
            int inserted = jdbc.update("""
                    INSERT IGNORE INTO a1_inbox
                      (consumer, event_key, payload_digest, processed_at)
                    VALUES (?,?,?,?)
                    """, CONSUMER, eventKey, sha256(payload),
                    java.time.LocalDateTime.ofInstant(now, ZoneOffset.UTC));
            if (inserted == 1) {
                projected++;
            }
        }
        return projected;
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

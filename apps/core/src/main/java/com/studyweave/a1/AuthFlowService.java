package com.studyweave.a1;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.HexFormat;
import java.util.Optional;

/** Short-lived browser capability for looking up or replaying the original authentication operation. */
@Service
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
public class AuthFlowService {
    public static final String COOKIE_NAME = "sw_a1_flow";
    public static final Duration TTL = Duration.ofHours(1);

    public record Flow(String secret, String digest) {
    }

    private final JdbcTemplate jdbc;
    private final String environment;

    public AuthFlowService(JdbcTemplate jdbc, @Value("${studyweave.a1.environment:local}") String environment) {
        this.jdbc = jdbc;
        this.environment = environment;
    }

    public Optional<Flow> resolve(String secret) {
        if (secret == null || !secret.matches("[0-9a-f]{64}")) return Optional.empty();
        String digest = digest(secret);
        return jdbc.query("""
                SELECT flow_digest FROM a1_auth_flows
                WHERE environment = ? AND flow_digest = ? AND expires_at > ?
                """, (row, number) -> new Flow(secret, row.getString(1)), environment, digest,
                LocalDateTime.now(ZoneOffset.UTC)).stream().findFirst();
    }

    public Flow issue() {
        String secret = Ulid.randomHex(32);
        String digest = digest(secret);
        LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
        jdbc.update("""
                DELETE FROM a1_auth_flows WHERE environment = ? AND expires_at <= ?
                ORDER BY expires_at LIMIT 100
                """, environment, now);
        jdbc.update("INSERT INTO a1_auth_flows (environment, flow_digest, expires_at) VALUES (?,?,?)",
                environment, digest, now.plus(TTL));
        return new Flow(secret, digest);
    }

    private static String digest(String secret) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest(("auth-flow:" + secret).getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException missing) {
            throw new IllegalStateException("SHA-256 unavailable", missing);
        }
    }
}

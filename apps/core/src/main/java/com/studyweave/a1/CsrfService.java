package com.studyweave.a1;

import org.springframework.stereotype.Service;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * CSRF tokens for state-changing A1 calls.
 *
 * The frozen bootstrap response carries a {@code csrf_token}, which only makes
 * sense if the write endpoints verify it. Tokens are single-use, short-lived and
 * kept in memory: A1 runs as a single isolated instance, and a durable store is
 * a deployment concern, not a correctness one at this stage.
 *
 * This is defence in depth on top of the SameSite=Lax session cookie, not a
 * replacement for it.
 */
@Service
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
public class CsrfService {

    private static final Duration TTL = Duration.ofHours(1);

    private record Grant(Instant expiresAt, String flowDigest) {
    }

    private final Map<String, Grant> live = new ConcurrentHashMap<>();

    public String issue(String flowDigest) {
        purgeExpired();
        String token = Ulid.randomHex(32);
        live.put(token, new Grant(Instant.now().plus(TTL), flowDigest));
        return token;
    }

    /** Consume the token; a second use of the same token is rejected. */
    public void consume(String token) {
        consume(token, null);
    }

    public void consume(String token, String flowDigest) {
        if (token == null || token.isBlank()) {
            throw new A1Exception("CSRF_REQUIRED", "csrf token is missing", 403);
        }
        Grant grant = live.get(token);
        if (grant == null || !Instant.now().isBefore(grant.expiresAt())
                || (flowDigest != null && !flowDigest.equals(grant.flowDigest())) || !live.remove(token, grant)) {
            throw new A1Exception("CSRF_INVALID", "csrf token is invalid or expired", 403);
        }
    }

    private void purgeExpired() {
        Instant now = Instant.now();
        live.entrySet().removeIf(e -> !now.isBefore(e.getValue().expiresAt()));
    }
}

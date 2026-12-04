package com.studyweave.a1;

import org.springframework.stereotype.Component;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

import java.time.Instant;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Simulated email channel.
 *
 * A1R9-21 forbids enabling real delivery before channel qualification, and the
 * C5 restrictions forbid live mail entirely. This component therefore never
 * opens a socket: the code is held in memory so the acceptance tests can read
 * it, and nothing is written to logs. A real adapter is a separate, unauthorized
 * slice.
 */
@Component
public class SimulatedEmailSender {

    public record Delivery(String email, String challengeId, String code, Instant at) {
    }

    private final Map<String, Delivery> latestByEmail = new ConcurrentHashMap<>();

    public void deliver(String email, String challengeId, String code) {
        latestByEmail.put(email.toLowerCase(), new Delivery(email, challengeId, code, Instant.now()));
    }

    /** Test hook: returns the most recent simulated code for an address, if any. */
    public Delivery latest(String email) {
        return latestByEmail.get(email.toLowerCase());
    }

    /**
     * Most recent delivery per address, newest first. Only the dev-only mailbox
     * endpoint reads this; it never appears in a production response because that
     * endpoint is not registered unless explicitly enabled.
     */
    public java.util.List<Delivery> recent() {
        return latestByEmail.values().stream()
                .sorted(java.util.Comparator.comparing(Delivery::at).reversed())
                .limit(20)
                .toList();
    }
}

package com.studyweave.a0;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * AUTH-A0 isolated foundation entry point.
 * Serves health/readiness only. No business routes, no auth, no mail,
 * no external AI, no charging. Non-health paths return 404 by default.
 */
@SpringBootApplication(scanBasePackages = "com.studyweave")
public class StudyweaveA0Application {

    /**
     * Fail fast (A0-08): the DB settings have no defaults. If any required
     * variable is missing or blank, refuse to start with a clear message
     * before Spring initializes anything. Spring's placeholder resolution
     * does NOT fail fast here: an unresolvable ${...} in
     * spring.datasource.url is passed through literally to the driver,
     * which fails later with a confusing message. This check makes the
     * failure immediate, explicit, and free of any fallback.
     */
    public static void main(String[] args) {
        for (String name : new String[] {
                "STUDYWEAVE_DB_URL", "STUDYWEAVE_DB_USER", "STUDYWEAVE_DB_PASSWORD"}) {
            String value = System.getenv(name);
            if (value == null || value.isBlank()) {
                throw new IllegalStateException(
                        "AUTH-A0: missing required configuration " + name
                        + " (no default; refusing to start)");
            }
        }
        // C4-RV-04: verify the configured datasource is really an approved
        // isolated, empty schema BEFORE Spring/Flyway starts. Configuration
        // overrides to non-isolated hosts/schemas will be rejected here.
        // A1 is opt-in: either the a1 profile or an explicit system property.
        // Anything else is treated as a plain A0 start, which must see an empty
        // schema (audit C5-A1-04 / C5-A1-05).
        boolean a1Enabled = "true".equalsIgnoreCase(System.getProperty("studyweave.a1.enabled", "false"))
                || System.getProperty("spring.profiles.active", "").contains("a1")
                || System.getenv().getOrDefault("SPRING_PROFILES_ACTIVE", "").contains("a1");
        IsolationGuard.verify(
                System.getenv("STUDYWEAVE_DB_URL"),
                System.getenv("STUDYWEAVE_DB_USER"),
                System.getenv("STUDYWEAVE_DB_PASSWORD"),
                a1Enabled);

        SpringApplication.run(StudyweaveA0Application.class, args);
    }
}

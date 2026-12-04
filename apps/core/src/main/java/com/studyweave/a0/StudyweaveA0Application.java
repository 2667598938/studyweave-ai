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
        // A1 is opt-in: either the a1 profile or an explicit property. Profile
        // lists are matched by exact token, not substring, so a profile named
        // "a1-preview" cannot accidentally enable the A1 slice.
        boolean a1Enabled = "true".equalsIgnoreCase(System.getProperty("studyweave.a1.enabled", "false"))
                || profileActive(System.getProperty("spring.profiles.active"))
                || profileActive(System.getenv("SPRING_PROFILES_ACTIVE"))
                || argsEnableA1(args);
        IsolationGuard.verify(
                System.getenv("STUDYWEAVE_DB_URL"),
                System.getenv("STUDYWEAVE_DB_USER"),
                System.getenv("STUDYWEAVE_DB_PASSWORD"),
                a1Enabled);

        SpringApplication.run(StudyweaveA0Application.class, args);
    }

    private static boolean profileActive(String profiles) {
        if (profiles == null || profiles.isBlank()) {
            return false;
        }
        for (String token : profiles.split(",")) {
            if ("a1".equals(token.trim())) {
                return true;
            }
        }
        return false;
    }

    /** Recognize --spring.profiles.active=a1 and --studyweave.a1.enabled=true on the CLI. */
    private static boolean argsEnableA1(String[] args) {
        if (args == null) {
            return false;
        }
        for (String arg : args) {
            if (arg == null) {
                continue;
            }
            if (arg.startsWith("--spring.profiles.active=")) {
                if (profileActive(arg.substring("--spring.profiles.active=".length()))) {
                    return true;
                }
            }
            if ("--studyweave.a1.enabled=true".equalsIgnoreCase(arg)) {
                return true;
            }
        }
        return false;
    }
}

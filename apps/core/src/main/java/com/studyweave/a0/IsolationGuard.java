package com.studyweave.a0;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * AUTH-A0 isolation guard (C4-RV-04 remediation).
 *
 * The original main() only checked that DB env vars were non-empty. It did
 * NOT verify that the datasource actually points at an approved ISOLATED
 * database, so a mis-set/overridden URL could connect to a non-isolated host
 * or schema with real business data. This guard fails fast BEFORE Spring
 * starts when:
 *   - the JDBC URL host is not loopback, or the port/schema is not allowlisted;
 *   - the target schema already contains tables this application did not create.
 *
 * C5 update (AUTH-A1 slice): a schema that this application already migrated is
 * no longer treated as "non-empty and therefore foreign". The rule is now:
 *   - empty schema                     -> allowed (first migration);
 *   - every table is a known A1 table
 *     AND flyway_schema_history has a
 *     successful entry                 -> allowed (our own migration);
 *   - any other table, or no flyway
 *     history                          -> refused, exactly as before.
 * The unknown-table refusal is what keeps a mis-pointed URL from touching a real
 * business database, so that protection is preserved rather than dropped.
 *
 * It performs one short, read-only connection to the configured URL — the
 * same URL Spring will use — and issues only metadata queries. No writes,
 * no external calls, no production access when configured correctly.
 */
final class IsolationGuard {
    // Approved isolated targets only. Extend ONLY with explicit authorization.
    private static final Set<String> ALLOWED_HOSTS = Set.of("127.0.0.1", "localhost");
    private static final Set<Integer> ALLOWED_PORTS = Set.of(13306);
    private static final Set<String> ALLOWED_SCHEMAS =
            Set.of("studyweave_a0", "studyweave_a1_contract_probe");

    /**
     * Tables this application is allowed to find in its own schema.
     * Must be kept in sync with db/migration/V*.sql; a table that appears here
     * without a migration, or a migration table missing from here, will make the
     * guard refuse — which is the intended fail-closed direction.
     */
    private static final Set<String> APPLICATION_TABLES = Set.of(
            "a1_users",
            "a1_login_identities",
            "a1_email_challenges",
            "a1_auth_sessions",
            "a1_auth_receipts",
            "a1_outbox",
            "a1_auth_limit_buckets",
            "a1_inbox",
            "a1_projection_state",
            "a1_projection_gap",
            "a1_inbox_conflict");

    // jdbc:mysql://host:port/schema?params
    private static final Pattern URL = Pattern.compile(
            "^jdbc:mysql://([^:/?]+):(\\d+)/([A-Za-z0-9_]+)(?:\\?.*)?$");

    private IsolationGuard() {}

    static void verify(String url, String user, String password, boolean allowMigratedSchema) {
        Matcher m = URL.matcher(url == null ? "" : url);
        if (!m.matches()) {
            throw new IllegalStateException("AUTH-A0 isolation guard: unrecognized DB URL format; refusing to start");
        }
        String host = m.group(1).toLowerCase();
        int port;
        String schema = m.group(3);
        try {
            port = Integer.parseInt(m.group(2));
        } catch (NumberFormatException e) {
            throw new IllegalStateException("AUTH-A0 isolation guard: invalid DB port; refusing to start");
        }
        if (!ALLOWED_HOSTS.contains(host) || !ALLOWED_PORTS.contains(port) || !ALLOWED_SCHEMAS.contains(schema)) {
            throw new IllegalStateException(
                    "AUTH-A0 isolation guard: target " + host + ":" + port + "/" + schema
                            + " is not an approved isolated database; refusing to start");
        }
        // Read-only check that the isolated schema has no business tables yet.
        try (Connection c = DriverManager.getConnection(url, user, password)) {
            Set<String> business = new LinkedHashSet<>();
            try (Statement s = c.createStatement();
                 ResultSet rs = s.executeQuery(
                         "SELECT table_name FROM information_schema.tables WHERE table_schema='" + schema
                                 + "' AND table_name NOT IN ('flyway_schema_history')")) {
                while (rs.next()) {
                    business.add(rs.getString(1));
                }
            }
            if (!business.isEmpty()) {
                // Audit C5-A1-04: a plain A0 start must never accept a schema that
                // already holds business tables. Only the explicitly activated A1
                // profile may run against its own migrated schema.
                if (!allowMigratedSchema) {
                    throw new IllegalStateException(
                            "AUTH-A0 isolation guard: schema " + schema + " is not empty ("
                                    + business + "); a plain A0 start requires an empty schema."
                                    + " Start with --spring.profiles.active=a1 for the A1 slice");
                }
                Set<String> unknown = new LinkedHashSet<>(business);
                unknown.removeAll(APPLICATION_TABLES);
                if (!unknown.isEmpty()) {
                    throw new IllegalStateException(
                            "AUTH-A0 isolation guard: schema " + schema
                                    + " contains tables this application never created: " + unknown
                                    + "; refusing to start (never autogrant or migrate a foreign DB)");
                }
                // All tables are ours; require real Flyway history before trusting it.
                boolean tracked = false;
                try (Statement s = c.createStatement();
                     ResultSet rs = s.executeQuery(
                             "SELECT COUNT(*) FROM flyway_schema_history WHERE success = 1")) {
                    tracked = rs.next() && rs.getInt(1) > 0;
                } catch (SQLException missingHistory) {
                    tracked = false;
                }
                if (!tracked) {
                    throw new IllegalStateException(
                            "AUTH-A1 isolation guard: schema " + schema
                                    + " has A1 tables but no successful flyway history;"
                                    + " refusing to start (state cannot be trusted)");
                }
            }
        } catch (SQLException e) {
            throw new IllegalStateException(
                    "AUTH-A0 isolation guard: cannot verify isolated DB state: " + e.getMessage(), e);
        }
    }
}

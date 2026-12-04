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
 *   - the target schema already contains business tables (non-empty DB).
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

    // jdbc:mysql://host:port/schema?params
    private static final Pattern URL = Pattern.compile(
            "^jdbc:mysql://([^:/?]+):(\\d+)/([A-Za-z0-9_]+)(?:\\?.*)?$");

    private IsolationGuard() {}

    static void verify(String url, String user, String password) {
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
                throw new IllegalStateException(
                        "AUTH-A0 isolation guard: schema " + schema + " is NOT empty; business tables present: "
                                + business + "; refusing to start (never autogrant or migrate a non-empty DB)");
            }
        } catch (SQLException e) {
            throw new IllegalStateException(
                    "AUTH-A0 isolation guard: cannot verify isolated DB state: " + e.getMessage(), e);
        }
    }
}

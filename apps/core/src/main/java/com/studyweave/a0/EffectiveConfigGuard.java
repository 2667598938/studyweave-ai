package com.studyweave.a0;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.SQLException;

/**
 * Audit C5-A1-05: IsolationGuard runs in main() and only sees the raw environment
 * variables. Anything that changes the *effective* configuration afterwards —
 * {@code --spring.datasource.url=...}, a config file, an env override — bypassed
 * that check entirely.
 *
 * This component runs inside the Spring context and reads the URL the DataSource
 * actually connected with ({@link java.sql.DatabaseMetaData#getURL()}), so an
 * override cannot slip through. It also rejects a non-loopback listen address,
 * because the A0/A1 slices are local-only.
 *
 * It verifies identity and binding, not emptiness: emptiness is IsolationGuard's
 * job at process start, and repeating it here would break the A1 profile, whose
 * schema is legitimately non-empty.
 */
@Component
final class EffectiveConfigGuard {

    EffectiveConfigGuard(DataSource dataSource,
                         @Value("${server.address:}") String serverAddress) {
        requireLoopbackBinding(serverAddress);
        requireAllowedTarget(dataSource);
    }

    private static void requireLoopbackBinding(String serverAddress) {
        if (serverAddress == null || serverAddress.isBlank()) {
            throw new IllegalStateException(
                    "effective config guard: server.address is not set; the service must bind"
                            + " to loopback explicitly, refusing to listen on all interfaces");
        }
        String normalized = serverAddress.trim().toLowerCase();
        if (!normalized.equals("127.0.0.1") && !normalized.equals("localhost")) {
            throw new IllegalStateException(
                    "effective config guard: server.address=" + serverAddress
                            + " is not loopback; refusing to start");
        }
    }

    private static void requireAllowedTarget(DataSource dataSource) {
        String url;
        try (Connection connection = dataSource.getConnection()) {
            url = connection.getMetaData().getURL();
        } catch (SQLException e) {
            throw new IllegalStateException(
                    "effective config guard: cannot read the effective JDBC URL: " + e.getMessage(), e);
        }
        if (url == null) {
            throw new IllegalStateException(
                    "effective config guard: driver reported no URL; refusing to start");
        }
        // C5-R3-05: exact host/port/schema plus a parameter allowlist. A
        // contains() check let a crafted URL with userinfo or a proxy parameter
        // pass while still pointing at a foreign target.
        JdbcTarget.parse(url).requireApproved();
    }
}

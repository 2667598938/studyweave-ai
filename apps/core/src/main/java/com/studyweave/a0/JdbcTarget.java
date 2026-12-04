package com.studyweave.a0;

import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Strict parser for the isolated JDBC target (audit C5-R3-05).
 *
 * The previous guards used {@code url.contains("127.0.0.1:13306/...")}, which a
 * crafted URL can satisfy while still pointing somewhere else (for example a
 * userinfo or proxy parameter). This parser extracts the exact host, port and
 * schema, rejects userinfo and every parameter outside a small allowlist, and
 * is used both before Spring creates the DataSource and against the URL the
 * driver reports after connecting.
 */
final class JdbcTarget {

    /** Approved isolated targets only. Extend ONLY with explicit authorization. */
    private static final Set<String> ALLOWED_HOSTS = Set.of("127.0.0.1", "localhost");
    private static final Set<Integer> ALLOWED_PORTS = Set.of(13306);
    private static final Set<String> ALLOWED_SCHEMAS =
            Set.of("studyweave_a0", "studyweave_a1_contract_probe");

    /**
     * Parameters that cannot change the connection target or execute code.
     * Anything not listed here is rejected: an allowlist is the only safe
     * default for a URL that may come from a command-line override.
     */
    private static final Set<String> ALLOWED_PARAMS = Set.of(
            "usessl", "allowpublickeyretrieval", "servertimezone",
            "connectiontimezone", "forceconnectiontimezonetosession",
            "characterencoding", "connecttimeout", "sockettimeout");

    private static final Pattern URL = Pattern.compile(
            "^jdbc:mysql://([^/?@]+)/(\\w+)(?:\\?([^#]*))?$");

    private final String host;
    private final int port;
    private final String schema;
    private final Map<String, String> params;

    private JdbcTarget(String host, int port, String schema, Map<String, String> params) {
        this.host = host;
        this.port = port;
        this.schema = schema;
        this.params = params;
    }

    static JdbcTarget parse(String url) {
        if (url == null || url.isBlank()) {
            throw new IllegalStateException("effective config guard: JDBC URL is empty; refusing to start");
        }
        Matcher m = URL.matcher(url.trim());
        if (!m.matches()) {
            throw new IllegalStateException(
                    "effective config guard: JDBC URL is not an exact jdbc:mysql://host:port/schema form;"
                            + " refusing to start");
        }
        String authority = m.group(1);
        int colon = authority.lastIndexOf(':');
        if (colon <= 0 || colon == authority.length() - 1) {
            throw new IllegalStateException(
                    "effective config guard: JDBC URL must name an explicit host and port; refusing to start");
        }
        String host = authority.substring(0, colon).toLowerCase(Locale.ROOT);
        int port;
        try {
            port = Integer.parseInt(authority.substring(colon + 1));
        } catch (NumberFormatException e) {
            throw new IllegalStateException(
                    "effective config guard: JDBC URL port is not numeric; refusing to start");
        }
        String schema = m.group(2);
        Map<String, String> params = new LinkedHashMap<>();
        if (m.group(3) != null && !m.group(3).isEmpty()) {
            for (String pair : m.group(3).split("&")) {
                int eq = pair.indexOf('=');
                if (eq <= 0 || eq == pair.length() - 1) {
                    throw new IllegalStateException(
                            "effective config guard: JDBC URL parameter is malformed; refusing to start");
                }
                String key = pair.substring(0, eq).toLowerCase(Locale.ROOT);
                if (!key.matches("[a-z0-9]+")) {
                    throw new IllegalStateException(
                            "effective config guard: JDBC URL parameter name is not allowed; refusing to start");
                }
                if (!ALLOWED_PARAMS.contains(key)) {
                    // Do not echo the value: it may carry a credential or a proxy.
                    throw new IllegalStateException(
                            "effective config guard: JDBC URL parameter '" + key
                                    + "' is not approved; refusing to start");
                }
                params.put(key, pair.substring(eq + 1));
            }
        }
        return new JdbcTarget(host, port, schema, params);
    }

    /** Fail unless the parsed target is one of the approved isolated databases. */
    void requireApproved() {
        if (!ALLOWED_HOSTS.contains(host) || !ALLOWED_PORTS.contains(port)
                || !ALLOWED_SCHEMAS.contains(schema)) {
            throw new IllegalStateException(
                    "effective config guard: target " + host + ":" + port + "/" + schema
                            + " is not an approved isolated target; refusing to start");
        }
    }

    String host() {
        return host;
    }

    int port() {
        return port;
    }

    String schema() {
        return schema;
    }
}

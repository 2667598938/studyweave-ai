package com.studyweave.gateway;

import org.springframework.jdbc.core.JdbcTemplate;

import java.math.BigDecimal;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;

/** The immutable text rate snapshot bound to a permit at the send boundary. */
record GatewayTextTariff(String version, String providerModel, String normalizerRevision, String cacheReadMode,
                         long maxCounter, BigDecimal inputRate, BigDecimal cacheRate, BigDecimal outputRate,
                         String claimedSha256) {
    static GatewayTextTariff lock(JdbcTemplate jdbc, String permitRef) {
        return jdbc.query("""
                SELECT rate_version,provider_model,normalizer_revision,cache_read_mode,max_counter,
                       input_rate,cache_rate,output_rate,claimed_sha256
                FROM gateway_send_tariffs WHERE environment='test' AND permit_ref=? FOR UPDATE
                """, (rs, row) -> new GatewayTextTariff(rs.getString(1), rs.getString(2), rs.getString(3),
                rs.getString(4), rs.getLong(5), rs.getBigDecimal(6), rs.getBigDecimal(7), rs.getBigDecimal(8),
                rs.getString(9)), permitRef).stream().findFirst().orElse(null);
    }

    String fingerprint(BigDecimal maxCost, String currency, List<String> budgets) {
        return digest(version, providerModel, normalizerRevision, cacheReadMode, maxCounter, inputRate, cacheRate,
                outputRate, maxCost, currency, digest(budgets.toArray()));
    }

    static String digest(Object... fields) {
        try {
            var digest = MessageDigest.getInstance("SHA-256");
            for (Object field : fields) {
                if (field == null) {
                    digest.update(ByteBuffer.allocate(4).putInt(-1).array());
                    continue;
                }
                byte[] bytes = field.toString().getBytes(StandardCharsets.UTF_8);
                digest.update(ByteBuffer.allocate(4).putInt(bytes.length).array());
                digest.update(bytes);
            }
            return HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException error) {
            throw new IllegalStateException("SHA-256 unavailable", error);
        }
    }
}

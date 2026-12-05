package com.studyweave.yc;

import org.springframework.jdbc.core.JdbcTemplate;

import java.math.BigInteger;

/** Frozen customer-facing text rate, independent from the provider cost tariff. */
record YcChargeQuote(String pricePath, long inputRate, long cacheRate, long outputRate,
                     String fingerprint, String claimedSha256) {
    private static final BigInteger MICROS_PER_YC = BigInteger.valueOf(1_000_000);

    static YcChargeQuote lock(JdbcTemplate jdbc, String permitRef) {
        return jdbc.query("""
                SELECT price_path_ref,input_micro_yc,cache_micro_yc,output_micro_yc,claimed_sha256,
                       SHA2(JSON_ARRAY(price_path_ref,rate_version,billing_rule,input_micro_yc,cache_micro_yc,output_micro_yc),256)
                FROM yc_charge_quotes WHERE environment='test' AND permit_ref=? FOR UPDATE
                """, (rs, row) -> new YcChargeQuote(rs.getString(1), rs.getLong(2), rs.getLong(3), rs.getLong(4),
                rs.getString(6), rs.getString(5)), permitRef).stream().findFirst().orElse(null);
    }

    long base(long input, long cached, long output) {
        BigInteger total = product(input, inputRate).add(product(cached, cacheRate)).add(product(output, outputRate));
        return total.add(MICROS_PER_YC.subtract(BigInteger.ONE)).divide(MICROS_PER_YC).longValueExact();
    }

    private static BigInteger product(long quantity, long rate) {
        return BigInteger.valueOf(quantity).multiply(BigInteger.valueOf(rate));
    }
}

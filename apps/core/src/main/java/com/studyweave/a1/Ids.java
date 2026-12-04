package com.studyweave.a1;

import java.security.SecureRandom;

/**
 * Physical row-id generation for BIGINT UNSIGNED primary keys.
 *
 * MySQL cannot AUTO_INCREMENT a column that is not the first column of a key,
 * and every A1 table is keyed by (environment, id). Ids are therefore generated
 * in the application as a 63-bit value: 43-bit millisecond timestamp shifted
 * left by 20 bits, plus 20 bits of randomness. This keeps ids time-ordered and
 * collision probability negligible at A1 volumes; the UNIQUE/PK constraints
 * remain the real guard.
 */
public final class Ids {

    private static final SecureRandom RANDOM = new SecureRandom();

    private Ids() {
    }

    public static long next() {
        return (System.currentTimeMillis() << 20) | (RANDOM.nextLong() & 0xFFFFFL);
    }
}

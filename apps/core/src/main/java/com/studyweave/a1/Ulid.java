package com.studyweave.a1;

import java.math.BigInteger;
import java.security.SecureRandom;
import java.util.regex.Pattern;

/**
 * ULID generation and validation.
 *
 * The frozen OpenAPI candidate constrains every opaque id to
 * {@code ^[0-7][0-9A-HJKMNP-TV-Z]{25}$} — a 26-character Crockford Base32
 * encoding of 128 bits (48-bit millisecond timestamp + 80-bit randomness).
 * The leading digit can only be 0-7 because 26*5 = 130 bits carry 128 bits of
 * payload. Generating ids without a central sequence keeps inserts independent
 * of any single-row counter.
 */
public final class Ulid {

    private static final char[] ALPHABET =
            "0123456789ABCDEFGHJKMNPQRSTVWXYZ".toCharArray();
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final Pattern SHAPE = Pattern.compile("^[0-7][0-9A-HJKMNP-TV-Z]{25}$");
    private static final BigInteger MASK31 = BigInteger.valueOf(31);

    private Ulid() {
    }

    /** Generate a new 26-character ULID with the current time. */
    public static String next() {
        long timestamp = System.currentTimeMillis();
        byte[] randomness = new byte[10];
        RANDOM.nextBytes(randomness);

        BigInteger value = BigInteger.valueOf(timestamp).shiftLeft(80)
                .or(new BigInteger(1, randomness));

        char[] out = new char[26];
        for (int i = 25; i >= 0; i--) {
            out[i] = ALPHABET[value.and(MASK31).intValue()];
            value = value.shiftRight(5);
        }
        return new String(out);
    }

    /** True only for strings that match the contract's id shape exactly. */
    public static boolean isValid(String candidate) {
        return candidate != null && SHAPE.matcher(candidate).matches();
    }

    /** Random lowercase hex, used for CSRF tokens and opaque secrets. */
    public static String randomHex(int bytes) {
        byte[] buf = new byte[bytes];
        RANDOM.nextBytes(buf);
        StringBuilder sb = new StringBuilder(bytes * 2);
        for (byte b : buf) {
            sb.append(Character.forDigit((b >> 4) & 0xF, 16));
            sb.append(Character.forDigit(b & 0xF, 16));
        }
        return sb.toString();
    }
}

package com.studyweave.a1;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * AUTH-A1 email-OTP auth slice (C5 autonomous candidate implementation).
 *
 * Scope implemented here: bootstrap, OTP issue/verify, register, login, session,
 * logout, receipt replay and the ten-session replacement flow (AUTH-01 Q5).
 *
 * Safety properties enforced in code:
 *  - no legacy password column is read or written anywhere (A1R9-02);
 *  - OTP codes and session secrets are only stored as salted hashes; neither is logged;
 *  - issue() returns the same shape whether or not the email exists (A1R9-09);
 *  - a replayed request_key returns the recorded outcome and never a new secret (A1R9-10);
 *  - register answers 201 CREATED or 200 ALREADY_CREATED only (A1R9-06/07);
 *  - token buckets are incremented with a conditional UPDATE so the cap cannot
 *    be oversold under concurrency (A1R9-12).
 *
 * Everything is CANDIDATE: no acceptance row is marked PASS by this class.
 */
@Service
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
public class AuthService {

    // Product rules (AUTH-03 / AUTH-A1-R3), not implementation defaults:
    // 6-digit code, 5 minutes valid, 60s resend, 5 wrong attempts per challenge,
    // 5 issues per email per hour and 10 per day, 10 concurrent sessions,
    // normal session 24h absolute / 2h idle, keep-signed-in 30d / 7d.
    private static final Duration CHALLENGE_TTL = Duration.ofMinutes(5);
    private static final Duration RESEND_DELAY = Duration.ofSeconds(60);
    private static final Duration PROOF_TTL = Duration.ofMinutes(10);
    private static final Duration REPLACEMENT_TTL = Duration.ofMinutes(10);
    private static final Duration SESSION_IDLE = Duration.ofHours(2);
    private static final Duration SESSION_ABSOLUTE = Duration.ofHours(24);
    private static final Duration SESSION_KEEP_IDLE = Duration.ofDays(7);
    private static final Duration SESSION_KEEP_ABSOLUTE = Duration.ofDays(30);
    private static final int MAX_ATTEMPTS = 5;
    private static final long ISSUE_CAP_PER_HOUR = 5;
    private static final long ISSUE_CAP_PER_DAY = 10;
    private static final int MAX_ACTIVE_SESSIONS = 10;
    private static final String PROVIDER = "EMAIL";

    private static final SecureRandom OTP_RANDOM = new SecureRandom();

    private final JdbcTemplate jdbc;
    private final SimulatedEmailSender mail;
    private final CsrfService csrf;
    private final String environment;
    private final String pepper;
    private final Duration resendDelay;
    /**
     * Runs a single statement in its own transaction so a failed attempt counter
     * survives the outer rollback (C5-A1-01). Spring's @Transactional cannot be
     * used for this from inside the same bean: the self-call bypasses the proxy.
     */
    private final TransactionTemplate independentTx;

    private record Proof(String emailDigest, String emailDisplay) {
    }

    public AuthService(JdbcTemplate jdbc,
                       SimulatedEmailSender mail,
                       CsrfService csrf,
                       PlatformTransactionManager txManager,
                       @Value("${studyweave.a1.environment:local}") String environment,
                       @Value("${studyweave.a1.otp-pepper:}") String configuredPepper,
                       @Value("${studyweave.a1.resend-delay-seconds:60}") long resendDelaySeconds) {
        this.jdbc = jdbc;
        this.mail = mail;
        this.csrf = csrf;
        this.environment = environment;
        this.pepper = (configuredPepper == null || configuredPepper.isBlank())
                ? Ulid.randomHex(16)
                : configuredPepper;
        this.resendDelay = Duration.ofSeconds(Math.max(0, resendDelaySeconds));
        this.independentTx = new TransactionTemplate(txManager);
        this.independentTx.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
    }

    // ------------------------------------------------------------------ bootstrap

    public A1Dtos.BootstrapResponse bootstrap() {
        return new A1Dtos.BootstrapResponse(
                Ulid.next(),
                csrf.issue(),
                Ulid.next(),
                Ulid.next(),
                "OPEN",
                Instant.now());
    }

    /** Enforced on every state-changing endpoint; see CsrfService. */
    public void requireCsrf(String token) {
        csrf.consume(token);
    }

    // ------------------------------------------------------------------ issue

    /**
     * Issue is deliberately NOT @Transactional. Holding one connection for the
     * whole request made concurrent callers queue on a two-connection pool and
     * turned a rate-limit rejection into a 500 (audit C5-R3-02). Each statement
     * below is short and autocommits; the receipt row still records intent before
     * any side effect, so a crash leaves a truthful UNKNOWN.
     */
    public A1Dtos.IssueResponse issue(A1Dtos.IssueRequest req) {
        require(req != null, "INVALID_REQUEST", "body is required");
        require(req.email() != null && !req.email().isBlank(), "INVALID_REQUEST", "email is required");
        require(req.requestKey() != null && req.requestKey().length() >= 16
                        && req.requestKey().length() <= 128,
                "INVALID_REQUEST", "request_key must be 16..128 chars");
        require("IDENTITY_DISCOVERY".equals(req.purpose()),
                "INVALID_REQUEST", "purpose must be IDENTITY_DISCOVERY");

        String email = normalizeEmail(req.email());
        String digest = sha256("email:" + email);
        String binding = requestDigest(email, req.purpose());
        verifyBinding(req.requestKey(), "issue", binding);

        Optional<A1Dtos.IssueResponse> replay = replayIssue(req.requestKey());
        if (replay.isPresent()) {
            return replay.get();
        }
        beginReceipt(req.requestKey(), "issue", binding);

        Instant now = Instant.now();
        // C5-R3-03: the cooldown check and the occupancy write run under the
        // same per-email row lock, so two concurrent requests cannot both pass.
        claimResendCooldown(digest, now);
        consumeBucket("issue:hour:" + digest, now.truncatedTo(ChronoUnit.HOURS),
                Duration.ofHours(1), ISSUE_CAP_PER_HOUR);
        consumeBucket("issue:day:" + digest, now.truncatedTo(ChronoUnit.DAYS),
                Duration.ofDays(1), ISSUE_CAP_PER_DAY);

        String challengeId = Ulid.next();
        String code = sixDigits();
        Instant expiresAt = now.plus(CHALLENGE_TTL);
        Instant resendAt = now.plus(resendDelay);

        // One live challenge per email: a new issue supersedes the previous one.
        jdbc.update("""
                UPDATE a1_email_challenges SET state = 'SUPERSEDED'
                WHERE environment = ? AND email_digest = ? AND state = 'ISSUED'
                """, environment, digest);

        jdbc.update("""
                INSERT INTO a1_email_challenges
                  (id, environment, email_digest, email_display, purpose, code_hash,
                   attempts, state, expires_at, resend_at, created_at, request_key)
                VALUES (?,?,?,?,?,?,0,'ISSUED',?,?,?,?)
                """,
                challengeId, environment, digest, email, req.purpose(),
                sha256("otp:" + challengeId + ":" + code + ":" + pepper),
                toDb(expiresAt), toDb(resendAt), toDb(now), req.requestKey());

        // Simulated channel only: the code never leaves the process and is not logged.
        mail.deliver(email, challengeId, code);

        A1Dtos.IssueResponse response = new A1Dtos.IssueResponse(
                requestIdOf(req.requestKey()), challengeId, "ACCEPTED", expiresAt, resendAt);
        completeReceipt(req.requestKey(), "ACCEPTED", challengeId, "ACCEPTED", 202);
        return response;
    }

    /**
     * C5-R3-03: a read-then-write cooldown let concurrent issues for the same
     * address both pass. The guard row is created idempotently, then locked with
     * SELECT ... FOR UPDATE; the timestamp check and the update happen inside
     * that lock, so exactly one caller per address can claim a resend window.
     */
    private void claimResendCooldown(String emailDigest, Instant now) {
        if (resendDelay.isZero()) {
            return;
        }
        jdbc.update("""
                INSERT IGNORE INTO a1_auth_resend_guards
                  (environment, email_digest, purpose, last_issued_at)
                VALUES (?,?,?,?)
                """, environment, emailDigest, "IDENTITY_DISCOVERY", toDb(Instant.EPOCH));

        independentTx.executeWithoutResult(status -> {
            List<Map<String, Object>> rows = jdbc.queryForList("""
                    SELECT last_issued_at FROM a1_auth_resend_guards
                    WHERE environment = ? AND email_digest = ? AND purpose = ?
                    FOR UPDATE
                    """, environment, emailDigest, "IDENTITY_DISCOVERY");
            if (rows.isEmpty()) {
                throw new IllegalStateException("resend guard row disappeared");
            }
            Instant last = toInstant(rows.get(0).get("last_issued_at"));
            // EPOCH marks a never-issued address; it must not be compared as a
            // real timestamp (1970 + 60s is always in the past anyway).
            if (last.toEpochMilli() > 0 && now.isBefore(last.plus(resendDelay))) {
                throw new A1Exception("RESEND_TOO_SOON",
                        "a challenge was issued recently; retry after "
                                + last.plus(resendDelay), 429);
            }
            jdbc.update("""
                    UPDATE a1_auth_resend_guards SET last_issued_at = ?
                    WHERE environment = ? AND email_digest = ? AND purpose = ?
                    """, toDb(now), environment, emailDigest, "IDENTITY_DISCOVERY");
        });
    }

    private Optional<A1Dtos.IssueResponse> replayIssue(String requestKey) {
        return terminalReceipt(requestKey).map(r -> new A1Dtos.IssueResponse(
                r.requestId(), r.resultRef(), "ACCEPTED",
                Instant.now().plus(CHALLENGE_TTL), Instant.now().plus(RESEND_DELAY)));
    }

    // ------------------------------------------------------------------ verify

    /**
     * Verify is deliberately NOT @Transactional. C5-R3-01/02: the old version
     * held an outer transaction and then opened a REQUIRES_NEW transaction for
     * the failure counter, so a burst of wrong codes could exhaust the pool and
     * leave the counter racing the success transition. Both transitions are now
     * single conditional UPDATEs that arbitrate in the database, and each
     * statement autocommits.
     */
    public A1Dtos.VerifyResponse verify(String challengeId, A1Dtos.VerifyRequest req) {
        require(Ulid.isValid(challengeId), "INVALID_REQUEST", "challenge id is invalid");
        require(req != null && req.code() != null && req.code().matches("[0-9]{6}"),
                "INVALID_REQUEST", "code must be 6 digits");
        require(req.requestKey() != null && req.requestKey().length() >= 16,
                "INVALID_REQUEST", "request_key is required");

        String binding = requestDigest(challengeId, req.code());
        verifyBinding(req.requestKey(), "verify", binding);

        Optional<A1Dtos.ReceiptResponse> replay = terminalReceipt(req.requestKey());
        if (replay.isPresent() && "VERIFIED".equals(replay.get().state())) {
            // A1R9-10: replaying a verify must not hand out another proof.
            return new A1Dtos.VerifyResponse(
                    replay.get().requestId(),
                    replay.get().resultCode() == null ? "LOGIN" : replay.get().resultCode(),
                    null, Instant.now().plus(PROOF_TTL));
        }
        beginReceipt(req.requestKey(), "verify", binding);

        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT email_digest, email_display, code_hash, attempts, state, expires_at
                FROM a1_email_challenges WHERE environment = ? AND id = ?
                """, environment, challengeId);
        require(!rows.isEmpty(), "CHALLENGE_NOT_FOUND", "challenge does not exist");
        Map<String, Object> row = rows.get(0);

        // Fast-path validation for a precise error code. The UPDATEs below
        // re-check every condition, so a concurrent transition cannot be missed.
        String state = String.valueOf(row.get("state"));
        require("ISSUED".equals(state), "CHALLENGE_NOT_ACTIVE", "challenge is not active");
        Instant expiresAt = toInstant(row.get("expires_at"));
        require(Instant.now().isBefore(expiresAt), "CHALLENGE_EXPIRED", "challenge expired");

        int attempts = ((Number) row.get("attempts")).intValue();
        require(attempts < MAX_ATTEMPTS, "TOO_MANY_ATTEMPTS", "too many attempts");

        String expected = String.valueOf(row.get("code_hash"));
        String actual = sha256("otp:" + challengeId + ":" + req.code() + ":" + pepper);
        if (!constantTimeEquals(expected, actual)) {
            // C5-R3-01: the counter is bumped with a condition that also covers
            // state, attempts and expiry, so a stale snapshot can never push the
            // counter past the cap or let an expired challenge count as a try.
            int bumped = jdbc.update("""
                    UPDATE a1_email_challenges
                       SET attempts = attempts + 1
                     WHERE environment = ? AND id = ?
                       AND state = 'ISSUED' AND attempts < ? AND expires_at > ?
                    """, environment, challengeId, MAX_ATTEMPTS, toDb(Instant.now()));
            if (bumped == 0) {
                // The challenge changed while we were comparing: report why.
                requireStillActive(challengeId);
            }
            throw new A1Exception("INVALID_CODE", "code is not correct", 401);
        }

        // C5-R3-01: exactly one verify may win, and only while the challenge is
        // still active, under the attempt cap and unexpired.
        int promoted = jdbc.update("""
                UPDATE a1_email_challenges SET state = 'VERIFIED'
                WHERE environment = ? AND id = ? AND state = 'ISSUED'
                  AND attempts < ? AND expires_at > ?
                """, environment, challengeId, MAX_ATTEMPTS, toDb(Instant.now()));
        if (promoted != 1) {
            requireStillActive(challengeId);
            throw new A1Exception("CHALLENGE_NOT_ACTIVE",
                    "challenge was already verified", 409);
        }

        String emailDigest = String.valueOf(row.get("email_digest"));
        String emailDisplay = String.valueOf(row.get("email_display"));
        String proofRef = "p1_" + Ulid.randomHex(24);
        Instant proofExpiry = Instant.now().plus(PROOF_TTL);
        // C5-R5-03: only a digest of the bearer credential is stored. A reader
        // of the database cannot redeem the proof_ref from this row.
        jdbc.update("""
                INSERT INTO a1_auth_proofs
                  (environment, proof_digest, email_digest, email_display, state,
                   expires_at, created_at)
                VALUES (?,?,?,?, 'OPEN', ?, ?)
                """, environment, sha256("proof:" + proofRef), emailDigest, emailDisplay,
                toDb(proofExpiry), toDb(Instant.now()));

        boolean existing = identityExists(emailDigest);
        String next = existing ? "LOGIN" : "CONFIRM_CREATE_OR_BIND";

        A1Dtos.VerifyResponse response =
                new A1Dtos.VerifyResponse(requestIdOf(req.requestKey()), next, proofRef, proofExpiry);
        // result_ref must stay a 26-char ULID per the contract; the proof itself
        // is deliberately not persisted in the receipt.
        completeReceipt(req.requestKey(), "VERIFIED", challengeId, next, 200);
        return response;
    }

    /** Re-read after a lost conditional-update race and report the precise reason. */
    private void requireStillActive(String challengeId) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT attempts, state, expires_at FROM a1_email_challenges
                WHERE environment = ? AND id = ?
                """, environment, challengeId);
        if (rows.isEmpty()) {
            throw new A1Exception("CHALLENGE_NOT_FOUND", "challenge does not exist", 404);
        }
        Map<String, Object> row = rows.get(0);
        String state = String.valueOf(row.get("state"));
        if (!"ISSUED".equals(state)) {
            throw new A1Exception("CHALLENGE_NOT_ACTIVE", "challenge is not active", 409);
        }
        if (!Instant.now().isBefore(toInstant(row.get("expires_at")))) {
            throw new A1Exception("CHALLENGE_EXPIRED", "challenge expired", 400);
        }
        if (((Number) row.get("attempts")).intValue() >= MAX_ATTEMPTS) {
            throw new A1Exception("TOO_MANY_ATTEMPTS", "too many attempts", 400);
        }
        // Still active but the conditional update lost: a concurrent caller won.
        throw new A1Exception("CHALLENGE_NOT_ACTIVE",
                "challenge was already verified", 409);
    }

    // ------------------------------------------------------------------ register

    @Transactional
    public A1Dtos.RegisterResponse register(A1Dtos.RegisterRequest req) {
        require(req != null, "INVALID_REQUEST", "body is required");
        require(req.requestKey() != null && req.requestKey().length() >= 16,
                "INVALID_REQUEST", "request_key is required");
        require(Boolean.TRUE.equals(req.confirmCreate()),
                "CONFIRM_REQUIRED", "confirm_create must be true");
        require(req.termsVersion() != null && req.termsVersion().length() == 26,
                "TERMS_NOT_ACCEPTED", "terms_version is required");
        require(req.privacyNoticeVersion() != null && req.privacyNoticeVersion().length() == 26,
                "PRIVACY_NOT_ACCEPTED", "privacy_notice_version is required");

        String binding = requestDigest(req.proofRef(), req.termsVersion(),
                req.privacyNoticeVersion(), req.confirmCreate());
        verifyBinding(req.requestKey(), "register", binding);

        Optional<A1Dtos.ReceiptResponse> replay = terminalReceipt(req.requestKey());
        if (replay.isPresent()) {
            A1Dtos.ReceiptResponse r = replay.get();
            boolean created = Integer.valueOf(201).equals(r.originalHttpStatus());
            return new A1Dtos.RegisterResponse(r.requestId(),
                    created ? "CREATED" : "ALREADY_CREATED",
                    "NOT_CREATED", r.resultRef(),
                    created ? null : "reauth");
        }

        beginReceipt(req.requestKey(), "register", binding);
        Proof proof = consumeProof(req.proofRef());
        // C5-R6-02: hold the identity namespace before the existence check, so
        // two different proofs for one address cannot both decide "no account".
        claimIdentityNamespace(proof.emailDigest());

        Optional<Identity> existing = identity(proof.emailDigest());
        if (existing.isPresent()) {
            String requestId = requestIdOf(req.requestKey());
            completeReceipt(req.requestKey(), "ALREADY_CREATED",
                    existing.get().publicId(), "ALREADY_CREATED", 200);
            return new A1Dtos.RegisterResponse(requestId, "ALREADY_CREATED",
                    "REAUTH_REQUIRED", existing.get().publicId(), "reauth");
        }

        Instant now = Instant.now();
        long userId = Ids.next();
        String publicId = Ulid.next();

        jdbc.update("""
                INSERT INTO a1_users (id, environment, public_id, status, created_at)
                VALUES (?,?,?,'ACTIVE',?)
                """, userId, environment, publicId, toDb(now));

        try {
            jdbc.update("""
                    INSERT INTO a1_login_identities
                      (id, environment, provider, key_digest, user_id, email_display,
                       verified_at, created_at)
                    VALUES (?,?,?,?,?,?,?,?)
                    """, Ids.next(), environment, PROVIDER, proof.emailDigest(),
                    userId, proof.emailDisplay(), toDb(now), toDb(now));
        } catch (DuplicateKeyException race) {
            // C5-R6-02: unreachable while the namespace claim is held (both
            // registrations serialize on it). It can only mean a writer that
            // bypassed this service. The transaction must roll back: returning
            // ALREADY_CREATED here used to commit the user row without any
            // identity, leaving an account that can neither log in nor register.
            throw new A1Exception("REGISTRATION_CONFLICT",
                    "identity namespace changed concurrently; retry the request", 409);
        }

        String requestId = requestIdOf(req.requestKey());
        completeReceipt(req.requestKey(), "CREATED", publicId, "CREATED", 201);
        enqueue("USER", publicId, 1, "USER_REGISTERED",
                Map.of("user_id", publicId, "provider", PROVIDER));
        return new A1Dtos.RegisterResponse(requestId, "CREATED", "NOT_CREATED", publicId, null);
    }

    // ------------------------------------------------------------------ login

    @Transactional
    public LoginOutcome login(A1Dtos.LoginRequest req) {
        require(req != null && req.requestKey() != null && req.requestKey().length() >= 16,
                "INVALID_REQUEST", "request_key is required");

        String binding = requestDigest(req.proofRef(), req.keepSignedIn());
        verifyBinding(req.requestKey(), "login", binding);

        Optional<A1Dtos.ReceiptResponse> replay = terminalReceipt(req.requestKey());
        if (replay.isPresent()) {
            // A1R9-10: a replay must never mint a new session secret.
            if ("REPLACEMENT_REQUIRED".equals(replay.get().state())) {
                String digest = replay.get().resultRef();
                // C5-R5-05 / R6-04: only the digest is stored, so the raw ref
                // cannot be read back. Re-arm the same intent with a fresh ref
                // (single use, short lived, same account and identity) instead
                // of persisting the credential. The previous ref dies here.
                requireReplacementIntentValid(digest);
                String ref = rotateReplacementRef(req.requestKey(), digest);
                return new LoginOutcome(new A1Dtos.LoginResponse(
                        replay.get().requestId(), "REPLACEMENT_REQUIRED", ref,
                        sessionsForReplacement(sha256("replacement:" + ref))), null);
            }
            return new LoginOutcome(new A1Dtos.LoginResponse(
                    replay.get().requestId(), "SESSION_CREATED", null, List.of()), null);
        }

        beginReceipt(req.requestKey(), "login", binding);
        Proof proof = consumeProof(req.proofRef());
        Identity identity = identity(proof.emailDigest())
                .orElseThrow(() -> new A1Exception("IDENTITY_NOT_FOUND",
                        "no account for this identity", 401));
        // C5-A1-08: a suspended or closed account must not obtain a session.
        require("ACTIVE".equals(identity.status()), "ACCOUNT_NOT_ACTIVE",
                "account is not active", 403);

        Instant now = Instant.now();
        boolean keep = Boolean.TRUE.equals(req.keepSignedIn());
        // C5-R5-01: lock the account row and re-check ACTIVE immediately before
        // issuing a replacement intent or creating a session.
        String accountStatus = lockUserStatus(identity.userId());
        require("ACTIVE".equals(accountStatus), "ACCOUNT_NOT_ACTIVE",
                "account is not active", 403);
        List<Map<String, Object>> active = lockActiveSessions(identity.userId());
        if (active.size() >= MAX_ACTIVE_SESSIONS) {
            // AUTH-01 Q5: do not mint an eleventh session and do not revoke
            // anything silently. Issue a limited-purpose intent and show the
            // user's own sessions; the explicit replacement call does the
            // revoke + create atomically.
            String replacementRef = Ulid.next();
            // C5-R6-04: only a digest of the credential is stored; the raw ref
            // exists in the response that created it and nowhere else.
            String replacementDigest = sha256("replacement:" + replacementRef);
            jdbc.update("""
                    INSERT INTO a1_auth_replacement_intents
                      (environment, replacement_digest, user_id, identity_id, keep_signed_in,
                       state, expires_at, created_at)
                    VALUES (?,?,?,?,?, 'OPEN', ?, ?)
                    """, environment, replacementDigest, identity.userId(), identity.id(),
                    keep, toDb(now.plus(REPLACEMENT_TTL)), toDb(now));
            String requestId = requestIdOf(req.requestKey());
            completeReceipt(req.requestKey(), "REPLACEMENT_REQUIRED",
                    replacementDigest, "REPLACEMENT_REQUIRED", 200);
            return new LoginOutcome(new A1Dtos.LoginResponse(
                    requestId, "REPLACEMENT_REQUIRED", replacementRef,
                    toSummaries(active, false)), null);
        }

        String sessionId = Ulid.next();
        String secret = Ulid.randomHex(32);
        String secretDigest = sha256("session:" + secret);
        // AUTH-A1-R3: normal 24h absolute / 2h idle; keep-signed-in 30d / 7d.
        Instant idle = now.plus(keep ? SESSION_KEEP_IDLE : SESSION_IDLE);
        Instant absolute = now.plus(keep ? SESSION_KEEP_ABSOLUTE : SESSION_ABSOLUTE);

        jdbc.update("""
                INSERT INTO a1_auth_sessions
                  (id, environment, user_id, identity_id, secret_digest, strength, state,
                   version, idle_expires_at, absolute_expires_at, created_at, revoked_at)
                VALUES (?,?,?,?,?,'EMAIL_LOW','ACTIVE',0,?,?,?,NULL)
                """, sessionId, environment, identity.userId(), identity.id(),
                secretDigest, toDb(idle), toDb(absolute), toDb(now));

        List<A1Dtos.SessionSummary> sessions = new ArrayList<>();
        sessions.add(new A1Dtos.SessionSummary(sessionId, now, idle, true));

        String requestId = requestIdOf(req.requestKey());
        completeReceipt(req.requestKey(), "SESSION_CREATED", sessionId, "SESSION_CREATED", 200);
        enqueue("SESSION", sessionId, 1, "SESSION_CREATED",
                Map.of("user_id", identity.publicId(), "strength", "EMAIL_LOW"));
        return new LoginOutcome(
                new A1Dtos.LoginResponse(requestId, "SESSION_CREATED", null, sessions),
                secret);
    }

    public record LoginOutcome(A1Dtos.LoginResponse body, String cookieSecret) {
    }

    /**
     * AUTH-01 Q5: revoke the selected session and create its replacement in one
     * transaction. The intent is single-use and short-lived; cancelling simply
     * lets it expire and changes nothing.
     */
    @Transactional
    public ReplacementOutcome replace(A1Dtos.ReplaceRequest req) {
        require(req != null, "INVALID_REQUEST", "body is required");
        require(req.replacementRef() != null && !req.replacementRef().isBlank(),
                "INVALID_REQUEST", "replacement_ref is required");
        require(Ulid.isValid(req.selectedSessionId()),
                "INVALID_REQUEST", "selected_session_id is invalid");
        require(req.requestKey() != null && req.requestKey().length() >= 16,
                "INVALID_REQUEST", "request_key is required");

        String binding = requestDigest(req.replacementRef(), req.selectedSessionId());
        verifyBinding(req.requestKey(), "replace", binding);

        Optional<A1Dtos.ReceiptResponse> replay = terminalReceipt(req.requestKey());
        if (replay.isPresent()) {
            return new ReplacementOutcome(new A1Dtos.ReplaceResponse(
                    replay.get().requestId(),
                    replay.get().resultCode() == null ? "SESSION_CREATED" : replay.get().resultCode()),
                    null, false);
        }
        beginReceipt(req.requestKey(), "replace", binding);

        // C5-R6-04: the presented ref is converted to the stored digest before
        // any lookup, so the raw credential is never used as a database key.
        String replacementDigest = sha256("replacement:" + req.replacementRef());

        // Find the account without locking, then lock it and re-read the intent.
        // The unlocked read only locates the row; every decision below happens
        // under the user lock (C5-R5-01).
        List<Map<String, Object>> hint = jdbc.queryForList("""
                SELECT user_id FROM a1_auth_replacement_intents
                WHERE environment = ? AND replacement_digest = ?
                """, environment, replacementDigest);
        require(!hint.isEmpty(), "REPLACEMENT_INVALID",
                "replacement intent is unknown or expired", 401);
        long userId = ((Number) hint.get(0).get("user_id")).longValue();

        String accountStatus = lockUserStatus(userId);
        require("ACTIVE".equals(accountStatus), "ACCOUNT_NOT_ACTIVE",
                "account is not active", 403);

        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT r.identity_id, r.keep_signed_in, r.state, r.expires_at, u.public_id
                FROM a1_auth_replacement_intents r
                JOIN a1_users u ON u.environment = r.environment AND u.id = r.user_id
                WHERE r.environment = ? AND r.replacement_digest = ?
                FOR UPDATE
                """, environment, replacementDigest);
        require(!rows.isEmpty(), "REPLACEMENT_INVALID",
                "replacement intent is unknown or expired", 401);
        Map<String, Object> row = rows.get(0);
        require("OPEN".equals(String.valueOf(row.get("state"))),
                "REPLACEMENT_CONSUMED", "replacement intent was already used", 409);
        require(Instant.now().isBefore(toInstant(row.get("expires_at"))),
                "REPLACEMENT_EXPIRED", "replacement intent expired", 401);

        long identityId = ((Number) row.get("identity_id")).longValue();
        Object keepRaw = row.get("keep_signed_in");
        boolean keep = keepRaw instanceof Boolean b ? b
                : keepRaw instanceof Number n && n.intValue() == 1;
        String publicId = String.valueOf(row.get("public_id"));
        Instant now = Instant.now();

        // C5-R5-02: recompute the live sessions under the same user lock and
        // require the selected session to still be one of them. An expired but
        // not-yet-revoked row cannot be swapped for a fresh active session.
        List<Map<String, Object>> active = lockActiveSessions(userId);
        boolean selectedStillActive = active.stream()
                .anyMatch(r -> req.selectedSessionId().equals(String.valueOf(r.get("id"))));
        require(selectedStillActive, "SESSION_NOT_ACTIVE",
                "the selected session is no longer active", 409);
        require(active.size() >= MAX_ACTIVE_SESSIONS, "REPLACEMENT_INVALID",
                "this account no longer needs a session replacement; authenticate again", 409);

        int revoked = jdbc.update("""
                UPDATE a1_auth_sessions SET state = 'REVOKED', revoked_at = ?
                WHERE environment = ? AND id = ? AND user_id = ? AND state = 'ACTIVE'
                """, toDb(now), environment, req.selectedSessionId(), userId);
        require(revoked == 1, "SESSION_NOT_ACTIVE",
                "the selected session is no longer active", 409);

        String sessionId = Ulid.next();
        String secret = Ulid.randomHex(32);
        Instant idle = now.plus(keep ? SESSION_KEEP_IDLE : SESSION_IDLE);
        Instant absolute = now.plus(keep ? SESSION_KEEP_ABSOLUTE : SESSION_ABSOLUTE);
        jdbc.update("""
                INSERT INTO a1_auth_sessions
                  (id, environment, user_id, identity_id, secret_digest, strength, state,
                   version, idle_expires_at, absolute_expires_at, created_at, revoked_at)
                VALUES (?,?,?,?,?,'EMAIL_LOW','ACTIVE',0,?,?,?,NULL)
                """, sessionId, environment, userId, identityId,
                sha256("session:" + secret), toDb(idle), toDb(absolute), toDb(now));

        jdbc.update("""
                UPDATE a1_auth_replacement_intents
                   SET state = 'CONSUMED', consumed_at = ?
                 WHERE environment = ? AND replacement_digest = ? AND state = 'OPEN'
                """, toDb(now), environment, replacementDigest);

        String requestId = requestIdOf(req.requestKey());
        completeReceipt(req.requestKey(), "SESSION_CREATED", sessionId, "SESSION_CREATED", 200);
        enqueue("SESSION", req.selectedSessionId(), 2, "SESSION_REVOKED",
                Map.of("reason", "replaced"));
        enqueue("SESSION", sessionId, 1, "SESSION_CREATED",
                Map.of("user_id", publicId, "strength", "EMAIL_LOW"));
        return new ReplacementOutcome(
                new A1Dtos.ReplaceResponse(requestId, "SESSION_CREATED"), secret, keep);
    }

    public record ReplacementOutcome(A1Dtos.ReplaceResponse body,
                                     String cookieSecret, boolean keepSignedIn) {
    }

    // ------------------------------------------------------------------ session

    public A1Dtos.SessionResponse session(String cookieSecret) {
        require(cookieSecret != null && !cookieSecret.isBlank(),
                "NOT_AUTHENTICATED", "session cookie is missing", 401);
        String digest = sha256("session:" + cookieSecret);
        // C5-R3-07: the linked account must still be ACTIVE. Without this join
        // condition a disabled account kept using its existing session.
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT s.id, s.absolute_expires_at, s.idle_expires_at, s.strength,
                       s.version, u.public_id
                FROM a1_auth_sessions s
                JOIN a1_users u ON u.environment = s.environment AND u.id = s.user_id
                WHERE s.environment = ? AND s.secret_digest = ? AND s.state = 'ACTIVE'
                  AND u.status = 'ACTIVE'
                  AND s.absolute_expires_at > ?
                """, environment, digest, toDb(Instant.now()));
        require(!rows.isEmpty(), "NOT_AUTHENTICATED", "session is not active", 401);
        Map<String, Object> row = rows.get(0);

        Instant idle = toInstant(row.get("idle_expires_at"));
        require(Instant.now().isBefore(idle), "SESSION_EXPIRED", "session expired", 401);

        return new A1Dtos.SessionResponse(
                String.valueOf(row.get("public_id")),
                String.valueOf(row.get("id")),
                toInstant(row.get("absolute_expires_at")),
                idle,
                String.valueOf(row.get("strength")),
                String.valueOf(row.get("version")));
    }

    /**
     * Resolve the authenticated account for a cookie, or reject the request.
     * Used by business modules (PLAN, ...) that need the internal user id for
     * scoped queries. The same authority as {@link #session}: active session,
     * active account, both windows still open.
     */
    public long requireUserId(String cookieSecret) {
        require(cookieSecret != null && !cookieSecret.isBlank(),
                "NOT_AUTHENTICATED", "session cookie is missing", 401);
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT s.user_id
                FROM a1_auth_sessions s
                JOIN a1_users u ON u.environment = s.environment AND u.id = s.user_id
                WHERE s.environment = ? AND s.secret_digest = ? AND s.state = 'ACTIVE'
                  AND u.status = 'ACTIVE'
                  AND s.absolute_expires_at > ? AND s.idle_expires_at > ?
                """, environment, sha256("session:" + cookieSecret),
                toDb(Instant.now()), toDb(Instant.now()));
        require(!rows.isEmpty(), "NOT_AUTHENTICATED", "session is not active", 401);
        return ((Number) rows.get(0).get("user_id")).longValue();
    }

    // ------------------------------------------------------------------ logout

    @Transactional
    public A1Dtos.LogoutResponse logout(String cookieSecret, A1Dtos.LogoutRequest req) {
        require(req != null && req.requestKey() != null && req.requestKey().length() >= 16,
                "INVALID_REQUEST", "request_key is required");

        verifyBinding(req.requestKey(), "logout", requestDigest("logout"));

        Optional<A1Dtos.ReceiptResponse> replay = terminalReceipt(req.requestKey());
        if (replay.isPresent()) {
            return new A1Dtos.LogoutResponse(replay.get().requestId(),
                    replay.get().resultCode() == null ? "ALREADY_REVOKED" : replay.get().resultCode());
        }

        beginReceipt(req.requestKey(), "logout", requestDigest("logout"));
        String requestId = requestIdOf(req.requestKey());
        if (cookieSecret == null || cookieSecret.isBlank()) {
            completeReceipt(req.requestKey(), "ALREADY_REVOKED", null, "ALREADY_REVOKED", 200);
            return new A1Dtos.LogoutResponse(requestId, "ALREADY_REVOKED");
        }

        String digest = sha256("session:" + cookieSecret);
        // Resolve the session id first: the event's aggregate id must be the same
        // aggregate that SESSION_CREATED used, otherwise the version sequence
        // starts at 2 for a brand-new aggregate and looks like a gap.
        List<Map<String, Object>> existing = jdbc.queryForList("""
                SELECT id FROM a1_auth_sessions
                WHERE environment = ? AND secret_digest = ?
                """, environment, digest);
        String sessionId = existing.isEmpty() ? null : String.valueOf(existing.get(0).get("id"));

        int changed = jdbc.update("""
                UPDATE a1_auth_sessions SET state = 'REVOKED', revoked_at = ?
                WHERE environment = ? AND secret_digest = ? AND state = 'ACTIVE'
                """, toDb(Instant.now()), environment, digest);

        String state = changed > 0 ? "REVOKED" : "ALREADY_REVOKED";
        completeReceipt(req.requestKey(), state, null, state, 200);
        if (changed > 0 && sessionId != null) {
            enqueue("SESSION", sessionId, 2, "SESSION_REVOKED",
                    Map.of("reason", "logout"));
        }
        return new A1Dtos.LogoutResponse(requestId, state);
    }

    // ------------------------------------------------------------------ receipt

    public A1Dtos.ReceiptResponse receiptFor(String requestKey) {
        A1Dtos.ReceiptResponse value = receipt(requestKey).orElseThrow(
                () -> new A1Exception("RECEIPT_NOT_FOUND", "no receipt for this key", 404));
        // C5-R5-05: the replacement ref is a redeemable credential. The public
        // receipt lookup has no subject binding, so it must not disclose it.
        if ("login".equals(value.command()) && "REPLACEMENT_REQUIRED".equals(value.state())) {
            return new A1Dtos.ReceiptResponse(value.requestId(), value.command(),
                    value.state(), null, value.resultCode(), value.originalHttpStatus());
        }
        return value;
    }

    // ------------------------------------------------------------------ internals

    private record Identity(long id, long userId, String publicId, String status) {
    }

    private boolean identityExists(String emailDigest) {
        return identity(emailDigest).isPresent();
    }

    private Optional<Identity> identity(String emailDigest) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT i.id, i.user_id, u.public_id, u.status
                FROM a1_login_identities i
                JOIN a1_users u ON u.environment = i.environment AND u.id = i.user_id
                WHERE i.environment = ? AND i.provider = ? AND i.key_digest = ?
                """, environment, PROVIDER, emailDigest);
        if (rows.isEmpty()) {
            return Optional.empty();
        }
        Map<String, Object> r = rows.get(0);
        return Optional.of(new Identity(
                ((Number) r.get("id")).longValue(),
                ((Number) r.get("user_id")).longValue(),
                String.valueOf(r.get("public_id")),
                String.valueOf(r.get("status"))));
    }

    /**
     * Single-use proof. A second use of the same proof is rejected, which is what
     * keeps a captured proof_ref from being replayed into a second account or session.
     */
    private Proof consumeProof(String proofRef) {
        require(proofRef != null && !proofRef.isBlank(),
                "PROOF_REQUIRED", "proof_ref is required", 401);
        String proofDigest = sha256("proof:" + proofRef);

        // C5-R5-03: lock the row, judge state and expiry inside the same
        // transaction, then write the single authority (the unique ledger row)
        // and the mirrored proof state together. A concurrent caller waits on
        // the row lock and then sees CONSUMED, so the unique insert cannot race.
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT email_digest, email_display, state, expires_at
                FROM a1_auth_proofs
                WHERE environment = ? AND proof_digest = ?
                FOR UPDATE
                """, environment, proofDigest);
        if (rows.isEmpty()) {
            throw new A1Exception("PROOF_INVALID", "proof is unknown or expired", 401);
        }
        Map<String, Object> row = rows.get(0);
        if (!"OPEN".equals(String.valueOf(row.get("state")))) {
            throw new A1Exception("PROOF_CONSUMED", "proof was already used", 401);
        }
        if (!Instant.now().isBefore(toInstant(row.get("expires_at")))) {
            throw new A1Exception("PROOF_EXPIRED", "proof expired", 401);
        }
        try {
            jdbc.update("""
                    INSERT INTO a1_auth_proof_consumptions
                      (environment, proof_digest, consumed_at)
                    VALUES (?,?,?)
                    """, environment, proofDigest, toDb(Instant.now()));
        } catch (DuplicateKeyException alreadyUsed) {
            throw new A1Exception("PROOF_CONSUMED", "proof was already used", 401);
        }
        int synced = jdbc.update("""
                UPDATE a1_auth_proofs
                   SET state = 'CONSUMED', consumed_at = ?
                 WHERE environment = ? AND proof_digest = ? AND state = 'OPEN'
                """, toDb(Instant.now()), environment, proofDigest);
        if (synced != 1) {
            throw new A1Exception("PROOF_CONSUMED", "proof was already used", 401);
        }
        return new Proof(String.valueOf(row.get("email_digest")),
                String.valueOf(row.get("email_display")));
    }

    /**
     * C5-A1-08 / C5-R3-06: lock the user row, then read the live sessions with a
     * current (locking) read. Under REPEATABLE READ a plain COUNT after the user
     * lock can still use the transaction's old snapshot and admit an extra
     * session; FOR UPDATE forces the read to see the latest committed rows.
     */
    private List<Map<String, Object>> lockActiveSessions(long userId) {
        jdbc.queryForList("""
                SELECT id FROM a1_users WHERE environment = ? AND id = ? FOR UPDATE
                """, environment, userId);
        return jdbc.queryForList("""
                SELECT id, created_at, idle_expires_at, absolute_expires_at
                FROM a1_auth_sessions
                WHERE environment = ? AND user_id = ? AND state = 'ACTIVE'
                  AND idle_expires_at > ? AND absolute_expires_at > ?
                ORDER BY created_at
                FOR UPDATE
                """, environment, userId,
                toDb(Instant.now()), toDb(Instant.now()));
    }

    private List<A1Dtos.SessionSummary> toSummaries(List<Map<String, Object>> rows,
                                                    boolean current) {
        List<A1Dtos.SessionSummary> out = new ArrayList<>();
        for (Map<String, Object> row : rows) {
            out.add(new A1Dtos.SessionSummary(
                    String.valueOf(row.get("id")),
                    toInstant(row.get("created_at")),
                    toInstant(row.get("idle_expires_at")),
                    current));
        }
        return out;
    }

    /**
     * The session list for a replacement intent, re-read on a replayed login.
     *
     * C5-R6-03: the same authority as a first issuance. Filtering on
     * state = 'ACTIVE' alone listed sessions whose idle or absolute window had
     * already ended; the user could pick one and then fail at redemption.
     */
    private List<A1Dtos.SessionSummary> sessionsForReplacement(String replacementDigest) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT s.id, s.created_at, s.idle_expires_at, s.absolute_expires_at
                FROM a1_auth_replacement_intents r
                JOIN a1_auth_sessions s
                  ON s.environment = r.environment AND s.user_id = r.user_id
                WHERE r.environment = ? AND r.replacement_digest = ? AND s.state = 'ACTIVE'
                  AND s.idle_expires_at > ? AND s.absolute_expires_at > ?
                ORDER BY s.created_at
                """, environment, replacementDigest,
                toDb(Instant.now()), toDb(Instant.now()));
        return toSummaries(rows, false);
    }

    /** C5-R6-02: serialize registration per identity namespace. */
    private void claimIdentityNamespace(String emailDigest) {
        jdbc.update("""
                INSERT IGNORE INTO a1_auth_identity_claims
                  (environment, provider, key_digest, created_at)
                VALUES (?,?,?,?)
                """, environment, PROVIDER, emailDigest, toDb(Instant.now()));
        jdbc.queryForList("""
                SELECT key_digest FROM a1_auth_identity_claims
                WHERE environment = ? AND provider = ? AND key_digest = ?
                FOR UPDATE
                """, environment, PROVIDER, emailDigest);
    }

    /**
     * C5-R6-04: re-arm an intent with a fresh credential. The stored value is a
     * digest, so a replayed login cannot read the original ref back; it mints a
     * new one for the SAME intent, which keeps the intent single-use and
     * invalidates the previous ref immediately.
     */
    private String rotateReplacementRef(String requestKey, String currentDigest) {
        String fresh = Ulid.next();
        String freshDigest = sha256("replacement:" + fresh);
        int rotated = jdbc.update("""
                UPDATE a1_auth_replacement_intents
                   SET replacement_digest = ?
                 WHERE environment = ? AND replacement_digest = ? AND state = 'OPEN'
                """, freshDigest, environment, currentDigest);
        require(rotated == 1, "REPLACEMENT_INVALID",
                "replacement intent is no longer valid; authenticate again", 409);
        jdbc.update("""
                UPDATE a1_auth_receipts SET result_ref = ?
                 WHERE environment = ? AND request_key = ?
                """, freshDigest, environment, requestKey);
        return fresh;
    }

    /** C5-R5-01: lock the account row and read its current status. */
    private String lockUserStatus(long userId) {
        List<String> rows = jdbc.queryForList("""
                SELECT status FROM a1_users WHERE environment = ? AND id = ? FOR UPDATE
                """, String.class, environment, userId);
        require(!rows.isEmpty(), "IDENTITY_NOT_FOUND", "no account for this identity", 401);
        return rows.get(0);
    }

    /** C5-R5-05 / R6-04: an intent returned on replay must still be redeemable. */
    private void requireReplacementIntentValid(String replacementDigest) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT r.state, r.expires_at, u.status
                FROM a1_auth_replacement_intents r
                JOIN a1_users u ON u.environment = r.environment AND u.id = r.user_id
                WHERE r.environment = ? AND r.replacement_digest = ?
                """, environment, replacementDigest);
        boolean valid = !rows.isEmpty()
                && "OPEN".equals(String.valueOf(rows.get(0).get("state")))
                && "ACTIVE".equals(String.valueOf(rows.get(0).get("status")))
                && Instant.now().isBefore(toInstant(rows.get(0).get("expires_at")));
        if (!valid) {
            throw new A1Exception("REPLACEMENT_INVALID",
                    "replacement intent is no longer valid; authenticate again", 409);
        }
    }

    private void consumeBucket(String key, Instant windowStart, Duration window, long cap) {
        String digest = sha256("bucket:" + key);
        Instant windowEnd = windowStart.plus(window);

        // INSERT IGNORE + conditional UPDATE instead of ON DUPLICATE KEY UPDATE:
        // MariaDB raises "Record has changed since last read" for the upsert when
        // two callers race, while two short autocommit statements serialize on the
        // row lock and keep the cap exact on both MySQL and MariaDB.
        jdbc.update("""
                INSERT IGNORE INTO a1_auth_limit_buckets
                  (environment, bucket_digest, window_start, window_end, used, held, cap)
                VALUES (?,?,?,?,0,0,?)
                """, environment, digest, toDb(windowStart), toDb(windowEnd), cap);

        int bumped = jdbc.update("""
                UPDATE a1_auth_limit_buckets SET used = used + 1
                WHERE environment = ? AND bucket_digest = ? AND window_start = ? AND used < cap
                """, environment, digest, toDb(windowStart));

        if (bumped == 0) {
            throw new A1Exception("RATE_LIMITED", "too many requests in this window", 429);
        }
    }

    private void enqueue(String aggregateType, String aggregateId, long version,
                         String eventType, Map<String, Object> payload) {
        // A1R9-20: payload keys are limited to non-secret business identifiers.
        String json = toJson(payload);
        jdbc.update("""
                INSERT INTO a1_outbox
                  (event_key, environment, aggregate_type, aggregate_id,
                   aggregate_version, event_type, payload, created_at)
                VALUES (?,?,?,?,?,?,?,?)
                """, Ulid.next(), environment, aggregateType, aggregateId,
                version, eventType, json, toDb(Instant.now()));
    }

    /**
     * A receipt that reached a terminal state. An UNKNOWN row means a previous
     * attempt did not finish, so it must not be replayed as if it were the answer
     * (A1R9-08: UNKNOWN carries no original HTTP status, code or result ref).
     */
    private Optional<A1Dtos.ReceiptResponse> terminalReceipt(String requestKey) {
        return receipt(requestKey).filter(r -> !"UNKNOWN".equals(r.state()));
    }

    private record ReceiptRow(String requestId, String command, String state,
                              String resultRef, String resultCode, Integer httpStatus,
                              String digest) {
    }

    /**
     * Record intent before doing any work, so a crash leaves a visible UNKNOWN.
     * C5-TX-01/02 remain open: a true atomic claim with owner token, lease and
     * failure classification needs its own receipt-state migration; changing
     * the INSERT result handling without that would break legitimate retries
     * after definitive 4xx failures in the non-transactional issue/verify
     * flows. Do not pretend this is solved.
     */
    private void beginReceipt(String requestKey, String command, String digest) {
        jdbc.update("""
                INSERT IGNORE INTO a1_auth_receipts
                  (environment, request_key, request_id, command, request_digest, state, created_at)
                VALUES (?,?,?,?,?,'UNKNOWN',?)
                """, environment, requestKey, Ulid.next(), command, digest, toDb(Instant.now()));
    }

    /**
     * C5-TX-03: the authoritative request id is the one stored on the receipt.
     * First responses and replays must expose the same value, so callers read
     * it back after beginReceipt instead of minting a second ULID.
     */
    private String requestIdOf(String requestKey) {
        return receiptRow(requestKey)
                .orElseThrow(() -> new A1Exception("RECEIPT_NOT_FOUND",
                        "receipt intent disappeared", 500))
                .requestId();
    }

    /**
     * C5-A1-06: a request key is bound to one command and one payload. Reusing a
     * key for a different command or body must fail loudly instead of returning
     * another request's outcome.
     */
    private void verifyBinding(String requestKey, String command, String digest) {
        receiptRow(requestKey).ifPresent(row -> {
            if (!command.equals(row.command())) {
                throw new A1Exception("COMMAND_MISMATCH",
                        "request_key was used for a different command", 409);
            }
            if (row.digest() != null && !digest.equals(row.digest())) {
                throw new A1Exception("IDEMPOTENCY_KEY_REUSED",
                        "request_key was used with a different payload", 409);
            }
        });
    }

    private Optional<ReceiptRow> receiptRow(String requestKey) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT request_id, command, state, result_ref, result_code,
                       original_http_status, request_digest
                FROM a1_auth_receipts WHERE environment = ? AND request_key = ?
                """, environment, requestKey);
        if (rows.isEmpty()) {
            return Optional.empty();
        }
        Map<String, Object> r = rows.get(0);
        Number status = (Number) r.get("original_http_status");
        return Optional.of(new ReceiptRow(
                String.valueOf(r.get("request_id")),
                String.valueOf(r.get("command")),
                String.valueOf(r.get("state")),
                (String) r.get("result_ref"),
                (String) r.get("result_code"),
                status == null ? null : status.intValue(),
                (String) r.get("request_digest")));
    }

    /** Stable digest over the command inputs; order is fixed per call site. */
    private static String requestDigest(Object... parts) {
        StringBuilder sb = new StringBuilder();
        for (Object part : parts) {
            sb.append(part == null ? "" : String.valueOf(part)).append('\u001f');
        }
        return sha256("req:" + sb);
    }

    /** Promote the intent row to its terminal outcome. */
    private void completeReceipt(String requestKey, String state,
                                 String resultRef, String resultCode, int httpStatus) {
        jdbc.update("""
                UPDATE a1_auth_receipts
                SET state = ?, result_ref = ?, result_code = ?, original_http_status = ?
                WHERE environment = ? AND request_key = ?
                """, state, resultRef, resultCode, httpStatus, environment, requestKey);
    }

    private Optional<A1Dtos.ReceiptResponse> receipt(String requestKey) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT request_id, command, state, result_ref, result_code, original_http_status
                FROM a1_auth_receipts WHERE environment = ? AND request_key = ?
                """, environment, requestKey);
        if (rows.isEmpty()) {
            return Optional.empty();
        }
        Map<String, Object> r = rows.get(0);
        Number status = (Number) r.get("original_http_status");
        return Optional.of(new A1Dtos.ReceiptResponse(
                String.valueOf(r.get("request_id")),
                String.valueOf(r.get("command")),
                String.valueOf(r.get("state")),
                (String) r.get("result_ref"),
                (String) r.get("result_code"),
                status == null ? null : status.intValue()));
    }

    private static String normalizeEmail(String raw) {
        String trimmed = raw.trim();
        int at = trimmed.lastIndexOf('@');
        require(at > 0 && at < trimmed.length() - 1, "INVALID_EMAIL", "email is malformed");
        return trimmed.substring(0, at).toLowerCase() + "@" + trimmed.substring(at + 1).toLowerCase();
    }

    private static String sixDigits() {
        // C5-A1-03: Math.random is predictable; OTP must use a CSPRNG.
        return Integer.toString(100000 + OTP_RANDOM.nextInt(900000));
    }

    /**
     * Store timestamps as UTC wall-clock in DATETIME(6). Timestamp.from(instant)
     * would silently use the JVM default zone, which made a freshly issued
     * challenge look expired by the local offset when read back. Writing and
     * reading both use ZoneOffset.UTC, so the round trip is zone-independent.
     */
    private static java.time.LocalDateTime toDb(Instant instant) {
        // Pass LocalDateTime straight to the driver. java.sql.Timestamp carries an
        // implicit JVM-zone conversion, which stored UTC instants shifted by the
        // local offset; LocalDateTime is written to DATETIME as-is.
        return java.time.LocalDateTime.ofInstant(instant, java.time.ZoneOffset.UTC);
    }

    /**
     * MySQL Connector/J 9 returns java.time.LocalDateTime for DATETIME columns
     * rather than java.sql.Timestamp. Both shapes are accepted here so the
     * mapping does not depend on the driver version. LocalDateTime is
     * interpreted in the JVM zone, which is the same zone toDb() wrote with,
     * so the round trip stays consistent.
     */
    private static Instant toInstant(Object value) {
        if (value instanceof java.sql.Timestamp ts) {
            // Read the wall-clock literally and pin it to UTC. Timestamp.toInstant()
            // would reinterpret it through the JVM zone and shift by the local offset.
            return ts.toLocalDateTime().toInstant(java.time.ZoneOffset.UTC);
        }
        if (value instanceof java.time.LocalDateTime ldt) {
            return ldt.toInstant(java.time.ZoneOffset.UTC);
        }
        if (value instanceof java.time.OffsetDateTime odt) {
            return odt.toInstant();
        }
        if (value instanceof Instant i) {
            return i;
        }
        throw new IllegalStateException("unexpected temporal value: "
                + (value == null ? "null" : value.getClass().getName()));
    }

    private static String sha256(String input) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(md.digest(input.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 unavailable", e);
        }
    }

    private static boolean constantTimeEquals(String a, String b) {
        if (a == null || b == null || a.length() != b.length()) {
            return false;
        }
        int diff = 0;
        for (int i = 0; i < a.length(); i++) {
            diff |= a.charAt(i) ^ b.charAt(i);
        }
        return diff == 0;
    }

    private static String toJson(Map<String, Object> payload) {
        StringBuilder sb = new StringBuilder("{");
        boolean first = true;
        for (Map.Entry<String, Object> e : payload.entrySet()) {
            if (!first) {
                sb.append(',');
            }
            first = false;
            sb.append('"').append(e.getKey().replace("\"", "")).append("\":\"")
                    .append(String.valueOf(e.getValue()).replace("\"", "")).append('"');
        }
        return sb.append('}').toString();
    }

    private static void require(boolean condition, String code, String message) {
        require(condition, code, message, 400);
    }

    private static void require(boolean condition, String code, String message, int status) {
        if (!condition) {
            throw new A1Exception(code, message, status);
        }
    }
}

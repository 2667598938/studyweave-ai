package com.studyweave.a1;

import java.time.Instant;
import java.util.List;

/**
 * Request/response payloads for the AUTH-A1 endpoints.
 *
 * Field names mirror the frozen OpenAPI candidate
 * (engineering-spec/product-freeze/reviews/AUTH-A1-R8-openapi-merged-candidate.json).
 * JSON is emitted in snake_case (see spring.jackson.property-naming-strategy),
 * so the Java names stay idiomatic while the wire format matches the contract.
 */
public final class A1Dtos {

    private A1Dtos() {
    }

    public record BootstrapResponse(
            String requestId,
            String csrfToken,
            String termsVersion,
            String privacyNoticeVersion,
            String registrationMode,
            Instant serverTime) {
    }

    public record IssueRequest(String email, String purpose, String requestKey) {
    }

    public record IssueResponse(
            String requestId,
            String challengeId,
            String state,
            Instant expiresAt,
            Instant resendAt) {
    }

    public record VerifyRequest(String code, String requestKey) {
    }

    public record VerifyResponse(
            String requestId,
            String next,
            String proofRef,
            Instant expiresAt) {
    }

    public record RegisterRequest(
            String proofRef,
            String termsVersion,
            String privacyNoticeVersion,
            Boolean confirmCreate,
            String requestKey) {
    }

    public record RegisterResponse(
            String requestId,
            String accountState,
            String sessionState,
            String userId,
            String loginContinuationRef) {
    }

    public record LoginRequest(String proofRef, Boolean keepSignedIn, String requestKey) {
    }

    public record SessionSummary(
            String sessionId,
            Instant createdAt,
            Instant idleExpiresAt,
            boolean current) {
    }

    public record LoginResponse(
            String requestId,
            String state,
            String replacementRef,
            List<SessionSummary> sessions) {
    }

    public record ReplaceRequest(String replacementRef, String selectedSessionId, String requestKey) {
    }

    public record ReplaceResponse(String requestId, String state) {
    }

    public record SessionResponse(
            String userId,
            String sessionId,
            Instant absoluteExpiresAt,
            Instant idleExpiresAt,
            String strength,
            String version) {
    }

    public record LogoutRequest(String requestKey) {
    }

    public record LogoutResponse(String requestId, String state) {
    }

    public record ReceiptResponse(
            String requestId,
            String command,
            String state,
            String resultRef,
            String resultCode,
            Integer originalHttpStatus) {
    }

    public record ErrorResponse(String code, String message, String requestId) {
    }
}

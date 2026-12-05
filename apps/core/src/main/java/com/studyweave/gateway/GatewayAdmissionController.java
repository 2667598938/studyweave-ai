package com.studyweave.gateway;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

@RestController
@Profile("a1 & gateway-admission")
public class GatewayAdmissionController {
    public record Receipt(String decision, String permitRef, String attemptId) { }

    private final GatewaySendAdmission admission;
    private final GatewayUsageSettlement settlement;
    private final byte[] serviceKey;

    GatewayAdmissionController(GatewaySendAdmission admission, GatewayUsageSettlement settlement,
                               @Value("${studyweave.gateway-admission.service-key}") String serviceKey) {
        if (!serviceKey.matches("[A-Za-z0-9_-]{32,256}")) {
            throw new IllegalStateException("The isolated gateway requires a dedicated service key");
        }
        this.admission = admission;
        this.settlement = settlement;
        this.serviceKey = serviceKey.getBytes(StandardCharsets.US_ASCII);
    }

    @PostMapping("/internal/model-dispatch/permits/{permitRef}/claim")
    public ResponseEntity<Receipt> claim(@PathVariable String permitRef,
                                         @RequestHeader(value = HttpHeaders.AUTHORIZATION, required = false) String header,
                                         @RequestBody(required = false) GatewaySendAdmission.Claim claim) {
        if (!authorized(header)) return unauthorized();
        var outcome = admission.claim(permitRef, claim);
        HttpStatus status = switch (outcome) {
            case SEND_STARTED -> HttpStatus.OK;
            case INVALID_ATTEMPT -> HttpStatus.BAD_REQUEST;
            case ALREADY_CONSUMED, IDEMPOTENCY_CONFLICT -> HttpStatus.CONFLICT;
            case INSUFFICIENT_PLATFORM_BUDGET, INSUFFICIENT_YC -> HttpStatus.TOO_MANY_REQUESTS;
            case YC_AUTHORITY_UNAVAILABLE, TARIFF_UNAVAILABLE -> HttpStatus.SERVICE_UNAVAILABLE;
            case UNAUTHORIZED_ATTEMPT, EXPIRED_AUTHORIZATION -> HttpStatus.FORBIDDEN;
        };
        Receipt receipt = outcome == GatewaySendAdmission.Outcome.SEND_STARTED
                ? new Receipt(outcome.name(), permitRef, claim.attemptId()) : new Receipt(outcome.name(), null, null);
        return ResponseEntity.status(status).cacheControl(CacheControl.noStore()).body(receipt);
    }

    @PostMapping("/internal/billing/usage-evidence")
    public ResponseEntity<GatewayUsageSettlement.Receipt> evidence(
            @RequestHeader(value = HttpHeaders.AUTHORIZATION, required = false) String header,
            @RequestBody(required = false) GatewayUsageSettlement.Evidence evidence) {
        if (!authorized(header)) return unauthorized();
        var receipt = settlement.record(evidence);
        HttpStatus status = switch (receipt.decision()) {
            case SETTLED, COST_OVERAGE -> HttpStatus.OK;
            case AWAIT_RECONCILIATION -> HttpStatus.ACCEPTED;
            case INVALID_EVIDENCE -> HttpStatus.BAD_REQUEST;
            case UNAUTHORIZED_EVIDENCE -> HttpStatus.FORBIDDEN;
            case EVIDENCE_CONFLICT -> HttpStatus.CONFLICT;
        };
        return ResponseEntity.status(status).cacheControl(CacheControl.noStore()).body(receipt);
    }

    private boolean authorized(String header) {
        return header != null && header.startsWith("Bearer ") && header.length() <= 263
                && MessageDigest.isEqual(serviceKey, header.substring(7).getBytes(StandardCharsets.UTF_8));
    }

    private static <T> ResponseEntity<T> unauthorized() {
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED).cacheControl(CacheControl.noStore())
                .header(HttpHeaders.WWW_AUTHENTICATE, "Bearer").build();
    }
}

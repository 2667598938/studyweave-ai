package com.studyweave.yc;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

@RestController
@Profile("a1 & yc-issuance")
public class YcMembershipController {
    private final YcMembershipFulfillment fulfillment;
    private final byte[] key;

    YcMembershipController(YcMembershipFulfillment fulfillment,
                           @Value("${studyweave.yc-issuance.service-key}") String key,
                           @Value("${studyweave.gateway-admission.service-key:}") String gatewayKey,
                           @Value("${studyweave.yc-settlement.service-key:}") String settlementKey) {
        if (!key.matches("[A-Za-z0-9_-]{32,256}") || key.equals(gatewayKey) || key.equals(settlementKey)) {
            throw new IllegalStateException("Isolated membership fulfillment requires a distinct service key");
        }
        this.fulfillment = fulfillment;
        this.key = key.getBytes(StandardCharsets.US_ASCII);
    }

    @PostMapping("/internal/billing/yc-memberships/{contractRef}/periods/{periodIndex}")
    public ResponseEntity<YcMembershipFulfillment.Result> fulfill(
            @PathVariable String contractRef, @PathVariable int periodIndex,
            @RequestHeader(value = HttpHeaders.AUTHORIZATION, required = false) String header) {
        if (header == null || !header.startsWith("Bearer ") || header.length() > 263
                || !MessageDigest.isEqual(key, header.substring(7).getBytes(StandardCharsets.UTF_8))) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED).cacheControl(CacheControl.noStore())
                    .header(HttpHeaders.WWW_AUTHENTICATE, "Bearer").build();
        }
        var result = fulfillment.fulfill(contractRef, periodIndex);
        HttpStatus status = switch (result.outcome()) {
            case ISSUED, RESOLUTION_REQUIRED -> HttpStatus.OK;
            case INVALID_PERIOD -> HttpStatus.BAD_REQUEST;
            case NOT_FOUND -> HttpStatus.NOT_FOUND;
            case NOT_DUE, AUTHORITY_UNAVAILABLE -> HttpStatus.CONFLICT;
        };
        return ResponseEntity.status(status).cacheControl(CacheControl.noStore()).body(result);
    }
}

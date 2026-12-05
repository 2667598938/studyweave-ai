package com.studyweave.yc;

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
@Profile("a1 & gateway-admission & yc-settlement")
public class YcChargeController {
    private final YcChargeSettlement settlement;
    private final byte[] key;

    YcChargeController(YcChargeSettlement settlement, @Value("${studyweave.yc-settlement.service-key}") String key,
                       @Value("${studyweave.gateway-admission.service-key}") String gatewayKey) {
        if (!key.matches("[A-Za-z0-9_-]{32,256}") || key.equals(gatewayKey)) {
            throw new IllegalStateException("Isolated YC settlement requires a distinct adjudication service key");
        }
        this.settlement = settlement;
        this.key = key.getBytes(StandardCharsets.US_ASCII);
    }

    @PostMapping("/internal/billing/yc-settlements/{permitRef}")
    public ResponseEntity<YcChargeSettlement.Result> settle(
            @PathVariable String permitRef,
            @RequestHeader(value = HttpHeaders.AUTHORIZATION, required = false) String header,
            @RequestBody(required = false) YcChargeSettlement.Request body) {
        if (header == null || !header.startsWith("Bearer ") || header.length() > 263
                || !MessageDigest.isEqual(key, header.substring(7).getBytes(StandardCharsets.UTF_8))) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED).cacheControl(CacheControl.noStore())
                    .header(HttpHeaders.WWW_AUTHENTICATE, "Bearer").build();
        }
        var result = settlement.settle(permitRef, body);
        HttpStatus status = switch (result.outcome()) {
            case SETTLED -> HttpStatus.OK;
            case INVALID_REQUEST -> HttpStatus.BAD_REQUEST;
            case NOT_FOUND -> HttpStatus.NOT_FOUND;
            case AWAIT_ADJUDICATION -> HttpStatus.ACCEPTED;
            case CONFLICT -> HttpStatus.CONFLICT;
        };
        return ResponseEntity.status(status).cacheControl(CacheControl.noStore()).body(result);
    }
}

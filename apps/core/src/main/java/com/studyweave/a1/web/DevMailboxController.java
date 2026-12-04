package com.studyweave.a1.web;

import com.studyweave.a1.SimulatedEmailSender;
import com.studyweave.a1.Ulid;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.time.Instant;
import java.util.List;

/**
 * Dev-only simulated mailbox.
 *
 * Why it exists: the candidate channel is simulated in-process, so a developer
 * driving the real UI in a browser has no way to read the OTP and cannot finish
 * the flow at all. Without this endpoint the only way to exercise the UI is a
 * test harness.
 *
 * Why it is safe: it is OFF by default (`studyweave.a1.simulated-mailbox-enabled`
 * is absent in every shipped profile), the bean is not created unless the flag is
 * set, and it additionally refuses any request that did not originate on
 * loopback. A1FlowIntegrationTest asserts the endpoint is 404 when the flag is
 * absent, so the backdoor cannot be reintroduced by a profile edit alone.
 *
 * It exposes the code of the simulated mailbox only — never a session secret,
 * never a stored credential.
 */
@RestController
@ConditionalOnProperty(prefix = "studyweave.a1", name = "simulated-mailbox-enabled",
        havingValue = "true")
@RequestMapping("/auth/dev")
public class DevMailboxController {

    private final SimulatedEmailSender mail;

    public DevMailboxController(SimulatedEmailSender mail) {
        this.mail = mail;
    }

    public record DeliveryResponse(String email, String challengeId, String code, Instant deliveredAt) {
    }

    @GetMapping("/mailbox")
    public ResponseEntity<List<DeliveryResponse>> mailbox(
            @RequestParam(value = "email", required = false) String email,
            HttpServletRequest request) {
        if (!isLoopback(request.getRemoteAddr())) {
            return ResponseEntity.status(403)
                    .body(List.of()); // no code path may answer a non-loopback caller
        }
        List<DeliveryResponse> out;
        if (email == null || email.isBlank()) {
            out = mail.recent().stream()
                    .map(d -> new DeliveryResponse(d.email(), d.challengeId(), d.code(), d.at()))
                    .toList();
        } else {
            SimulatedEmailSender.Delivery delivery = mail.latest(email.trim());
            out = delivery == null ? List.of()
                    : List.of(new DeliveryResponse(
                            delivery.email(), delivery.challengeId(), delivery.code(), delivery.at()));
        }
        return ResponseEntity.ok()
                .header("Cache-Control", "no-store")
                .body(out);
    }

    private static boolean isLoopback(String address) {
        if (address == null) {
            return false;
        }
        if ("127.0.0.1".equals(address) || "::1".equals(address) || "0:0:0:0:0:0:0:1".equals(address)) {
            return true;
        }
        try {
            return InetAddress.getByName(address).isLoopbackAddress();
        } catch (UnknownHostException e) {
            return false;
        }
    }
}

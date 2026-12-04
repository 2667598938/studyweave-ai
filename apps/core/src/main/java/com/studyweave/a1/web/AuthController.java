package com.studyweave.a1.web;

import com.studyweave.a1.A1Dtos;
import com.studyweave.a1.AuthService;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseCookie;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CookieValue;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

import jakarta.servlet.http.HttpServletResponse;
import java.time.Duration;

/**
 * AUTH-A1 HTTP surface, matching the frozen OpenAPI candidate paths exactly:
 * bootstrap, issue, verify, register, login, session, logout, receipt, replacement.
 *
 * The session secret lives only in an HttpOnly SameSite=Lax cookie scoped to
 * /auth. It is never accepted from a query parameter or a request body, so an
 * anonymous link cannot stand in for a real session (A1R9-11).
 */
@RestController
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
@RequestMapping("/auth")
public class AuthController {

    static final String COOKIE = "sw_a1_session";

    private final AuthService service;
    private final boolean cookieSecure;

    public AuthController(AuthService service,
                          @org.springframework.beans.factory.annotation.Value(
                                  "${studyweave.a1.cookie-secure:false}") boolean cookieSecure) {
        this.service = service;
        this.cookieSecure = cookieSecure;
    }

    @GetMapping("/bootstrap")
    public A1Dtos.BootstrapResponse bootstrap() {
        return service.bootstrap();
    }

    @PostMapping("/email/challenges")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public A1Dtos.IssueResponse issue(@RequestBody A1Dtos.IssueRequest request) {
        return service.issue(request);
    }

    @PostMapping("/email/challenges/{id}/verify")
    public A1Dtos.VerifyResponse verify(@PathVariable("id") String challengeId,
                                        @RequestBody A1Dtos.VerifyRequest request) {
        return service.verify(challengeId, request);
    }

    @PostMapping("/register")
    public ResponseEntity<A1Dtos.RegisterResponse> register(
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.RegisterRequest request) {
        service.requireCsrf(csrf);
        A1Dtos.RegisterResponse response = service.register(request);
        HttpStatus status = "CREATED".equals(response.accountState())
                ? HttpStatus.CREATED
                : HttpStatus.OK;
        return ResponseEntity.status(status).body(response);
    }

    @PostMapping("/login")
    public ResponseEntity<A1Dtos.LoginResponse> login(
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.LoginRequest request,
            HttpServletResponse httpResponse) {
        service.requireCsrf(csrf);
        AuthService.LoginOutcome outcome = service.login(request);
        if (outcome.cookieSecret() != null) {
            httpResponse.addHeader(HttpHeaders.SET_COOKIE,
                    sessionCookie(outcome.cookieSecret(),
                            Boolean.TRUE.equals(request.keepSignedIn())).toString());
        }
        return ResponseEntity.ok(outcome.body());
    }

    /**
     * The cookie must live as long as the server-side session's absolute window
     * (24h normal, 30d keep-signed-in). A 12h cookie used to cut a 24h session
     * short. Path=/ so future authenticated endpoints outside /auth also receive
     * it; SameSite=Lax plus the CSRF token remains the write protection.
     */
    private ResponseCookie sessionCookie(String secret, boolean keepSignedIn) {
        return ResponseCookie.from(COOKIE, secret)
                .httpOnly(true)
                // Configurable: false only for the loopback candidate run. Any
                // real deployment must set studyweave.a1.cookie-secure=true and
                // use the __Host-sw_session name required by AUTH-A1-R4.
                .secure(cookieSecure)
                .sameSite("Lax")
                .path("/")
                .maxAge(keepSignedIn ? Duration.ofDays(30) : Duration.ofHours(24))
                .build();
    }

    @GetMapping("/session")
    public A1Dtos.SessionResponse session(
            @CookieValue(name = COOKIE, required = false) String secret) {
        return service.session(secret);
    }

    @PostMapping("/logout")
    public A1Dtos.LogoutResponse logout(
            @CookieValue(name = COOKIE, required = false) String secret,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.LogoutRequest request,
            HttpServletResponse httpResponse) {
        service.requireCsrf(csrf);
        A1Dtos.LogoutResponse response = service.logout(secret, request);
        ResponseCookie cleared = ResponseCookie.from(COOKIE, "")
                .httpOnly(true)
                .secure(cookieSecure)
                .sameSite("Lax")
                .path("/")
                .maxAge(Duration.ZERO)
                .build();
        httpResponse.addHeader(HttpHeaders.SET_COOKIE, cleared.toString());
        return response;
    }

    @GetMapping("/receipts/{requestKey}")
    public A1Dtos.ReceiptResponse receipt(@PathVariable String requestKey) {
        return service.receiptFor(requestKey);
    }

    @PostMapping("/session-replacement")
    public ResponseEntity<A1Dtos.ReplaceResponse> replace(
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.ReplaceRequest request,
            HttpServletResponse httpResponse) {
        service.requireCsrf(csrf);
        AuthService.ReplacementOutcome outcome = service.replace(request);
        if (outcome.cookieSecret() != null) {
            httpResponse.addHeader(HttpHeaders.SET_COOKIE,
                    sessionCookie(outcome.cookieSecret(), outcome.keepSignedIn()).toString());
        }
        return ResponseEntity.ok(outcome.body());
    }
}

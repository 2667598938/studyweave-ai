package com.studyweave.a1.web;

import com.studyweave.a1.A1Dtos;
import com.studyweave.a1.A1Exception;
import com.studyweave.a1.AuthFlowService;
import com.studyweave.a1.AuthService;
import org.springframework.http.CacheControl;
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
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

import jakarta.servlet.http.HttpServletResponse;
import java.time.Duration;

/**
 * AUTH-A1 HTTP surface, matching the frozen OpenAPI candidate paths exactly:
 * bootstrap, issue, verify, register, login, session, logout, receipt, replacement.
 *
 * The session secret is sent in an HttpOnly cookie. A separate /auth cookie
 * carries the browser credential for challenge, write and receipt scope.
 */
@RestController
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
@RequestMapping("/auth")
public class AuthController {

    static final String COOKIE = "sw_a1_session";

    private final AuthService service;
    private final AuthFlowService flows;
    private final boolean cookieSecure;

    public AuthController(AuthService service, AuthFlowService flows,
                          @org.springframework.beans.factory.annotation.Value(
                                  "${studyweave.a1.cookie-secure:false}") boolean cookieSecure) {
        this.service = service;
        this.flows = flows;
        this.cookieSecure = cookieSecure;
    }

    @GetMapping("/bootstrap")
    public A1Dtos.BootstrapResponse bootstrap(
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            HttpServletResponse response) {
        response.setHeader(HttpHeaders.CACHE_CONTROL, "no-store");
        return service.bootstrap(openFlow(browser, response));
    }

    @PostMapping("/email/challenges")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public A1Dtos.IssueResponse issue(
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            @RequestBody A1Dtos.IssueRequest request, HttpServletResponse response) {
        response.setHeader(HttpHeaders.CACHE_CONTROL, "no-store");
        return service.issue(openFlow(browser, response), request);
    }

    @PostMapping("/email/challenges/{id}/verify")
    public A1Dtos.VerifyResponse verify(
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            @PathVariable("id") String challengeId, @RequestBody A1Dtos.VerifyRequest request,
            HttpServletResponse response) {
        response.setHeader(HttpHeaders.CACHE_CONTROL, "no-store");
        return service.verify(requireFlow(browser), challengeId, request);
    }

    @PostMapping("/register")
    public ResponseEntity<A1Dtos.RegisterResponse> register(
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.RegisterRequest request) {
        AuthFlowService.Flow flow = requireFlow(browser);
        service.requireCsrf(csrf, flow);
        A1Dtos.RegisterResponse response = service.register(flow, request);
        HttpStatus status = "CREATED".equals(response.accountState())
                ? HttpStatus.CREATED
                : HttpStatus.OK;
        return ResponseEntity.status(status).body(response);
    }

    @PostMapping("/login")
    public ResponseEntity<A1Dtos.LoginResponse> login(
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.LoginRequest request,
            HttpServletResponse httpResponse) {
        httpResponse.setHeader(HttpHeaders.CACHE_CONTROL, "no-store");
        AuthFlowService.Flow flow = requireFlow(browser);
        service.requireCsrf(csrf, flow);
        AuthService.LoginOutcome outcome = service.login(flow, request);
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
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.LogoutRequest request,
            HttpServletResponse httpResponse) {
        AuthFlowService.Flow flow = requireFlow(browser);
        service.requireCsrf(csrf, flow);
        A1Dtos.LogoutResponse response = service.logout(flow, secret, request);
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
    public ResponseEntity<A1Dtos.ReceiptResponse> receipt(
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            @CookieValue(name = COOKIE, required = false) String originalSession,
            @PathVariable String requestKey, @RequestParam(required = false) String command,
            HttpServletResponse response) {
        response.setHeader(HttpHeaders.CACHE_CONTROL, "no-store");
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .body(service.receiptFor(flows.resolve(browser).orElse(null), originalSession, requestKey, command));
    }

    @PostMapping("/session-replacement")
    public ResponseEntity<A1Dtos.ReplaceResponse> replace(
            @CookieValue(name = AuthFlowService.COOKIE_NAME, required = false) String browser,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody A1Dtos.ReplaceRequest request,
            HttpServletResponse httpResponse) {
        httpResponse.setHeader(HttpHeaders.CACHE_CONTROL, "no-store");
        AuthFlowService.Flow flow = requireFlow(browser);
        service.requireCsrf(csrf, flow);
        AuthService.ReplacementOutcome outcome = service.replace(flow, request);
        if (outcome.cookieSecret() != null) {
            httpResponse.addHeader(HttpHeaders.SET_COOKIE,
                    sessionCookie(outcome.cookieSecret(), outcome.keepSignedIn()).toString());
        }
        return ResponseEntity.ok(outcome.body());
    }

    private AuthFlowService.Flow openFlow(String browser, HttpServletResponse response) {
        return flows.resolve(browser).orElseGet(() -> {
            AuthFlowService.Flow issued = flows.issue();
            ResponseCookie cookie = ResponseCookie.from(AuthFlowService.COOKIE_NAME, issued.secret())
                    .httpOnly(true).secure(cookieSecure).sameSite("Lax").path("/auth")
                    .maxAge(AuthFlowService.TTL).build();
            response.addHeader(HttpHeaders.SET_COOKIE, cookie.toString());
            return issued;
        });
    }

    private AuthFlowService.Flow requireFlow(String browser) {
        return flows.resolve(browser).orElseThrow(() ->
                new A1Exception("REAUTH_REQUIRED", "restart authentication in this browser", 409));
    }
}

package com.studyweave.a1;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.Cookie;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

@SpringBootTest(classes = com.studyweave.a0.StudyweaveA0Application.class, properties = {
        "studyweave.a1.enabled=true",
        "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1",
        "studyweave.a1.resend-delay-seconds=0"})
@AutoConfigureMockMvc
class A1BrowserBindingIntegrationTest {

    @Autowired private MockMvc mvc;
    @Autowired private ObjectMapper json;
    @Autowired private SimulatedEmailSender mail;
    @Autowired private org.springframework.jdbc.core.JdbcTemplate jdbc;

    private record Browser(Cookie cookie, JsonNode bootstrap) {
        String csrf() {
            return bootstrap.get("csrf_token").asText();
        }
    }

    @Test
    void onlyTheOriginalBrowserCanReadOrReplayAndUseTheIssuedProof() throws Exception {
        Browser original = browser();
        Browser other = browser();
        String email = "browser-" + Ulid.next() + "@example.com";
        String issueKey = Ulid.next();
        Map<String, String> issue = Map.of("email", email, "purpose", "IDENTITY_DISCOVERY", "request_key", issueKey);
        MvcResult issued = postCall("/auth/email/challenges", original, null, issue);
        assertThat(issued.getResponse().getStatus()).isEqualTo(202);
        JsonNode originalIssue = body(issued);

        assertThat(postCall("/auth/email/challenges", other, null, issue).getResponse().getStatus()).isEqualTo(404);
        String receiptPath = "/auth/receipts/" + issueKey;
        assertThat(mvc.perform(get(receiptPath).param("command", "issue")).andReturn().getResponse().getStatus()).isEqualTo(404);
        assertThat(mvc.perform(get(receiptPath).param("command", "issue").cookie(other.cookie())).andReturn()
                .getResponse().getStatus()).isEqualTo(404);
        MvcResult read = mvc.perform(get(receiptPath).param("command", "issue").cookie(original.cookie())).andReturn();
        assertThat(read.getResponse().getHeader("Cache-Control")).contains("no-store");
        assertThat(body(read).get("state").asText()).isEqualTo("ACCEPTED");
        assertThat(body(read).get("result_ref").asText()).isEqualTo(originalIssue.get("challenge_id").asText());
        assertThat(body(postCall("/auth/email/challenges", original, null, issue))).isEqualTo(originalIssue);
        assertThat(jdbc.queryForObject("SELECT COUNT(*) FROM a1_auth_flows WHERE flow_digest = ?", Integer.class,
                original.cookie().getValue())).isZero();

        String verifyPath = "/auth/email/challenges/" + originalIssue.get("challenge_id").asText() + "/verify";
        String verifyKey = Ulid.next();
        String code = mail.latest(email).code();
        assertThat(postCall(verifyPath, other, null, Map.of("code", code, "request_key", Ulid.next()))
                .getResponse().getStatus()).isEqualTo(400);
        Map<String, String> verification = Map.of("code", code, "request_key", verifyKey);
        MvcResult verified = postCall(verifyPath, original, null, verification);
        assertThat(verified.getResponse().getStatus()).isEqualTo(200);
        MvcResult replay = postCall(verifyPath, original, null, verification);
        assertThat(replay.getResponse().getStatus()).isEqualTo(409);
        assertThat(body(replay).get("code").asText()).isEqualTo("REAUTH_REQUIRED");
        assertThat(body(replay).get("request_id")).isEqualTo(body(verified).get("request_id"));
        JsonNode verifyReceipt = body(mvc.perform(get("/auth/receipts/" + verifyKey).param("command", "verify")
                .cookie(original.cookie())).andReturn());
        assertThat(verifyReceipt.get("state").asText()).isEqualTo("COMMITTED");
        assertThat(verifyReceipt.path("result_ref").isNull()).isTrue();

        Map<String, Object> registration = Map.of("request_key", Ulid.next(), "confirm_create", true,
                "proof_ref", body(verified).get("proof_ref").asText(),
                "terms_version", original.bootstrap().get("terms_version").asText(),
                "privacy_notice_version", original.bootstrap().get("privacy_notice_version").asText());
        assertThat(postCall("/auth/register", original, other.csrf(), registration).getResponse().getStatus()).isEqualTo(403);
        MvcResult foreignProof = postCall("/auth/register", other, other.csrf(), registration);
        assertThat(foreignProof.getResponse().getStatus()).isEqualTo(401);
        assertThat(body(foreignProof).get("code").asText()).isEqualTo("PROOF_INVALID");
        Map<String, Object> originalRegistration = new java.util.HashMap<>(registration);
        originalRegistration.put("request_key", Ulid.next());
        assertThat(postCall("/auth/register", original, original.csrf(), originalRegistration)
                .getResponse().getStatus()).isEqualTo(201);
    }

    private Browser browser() throws Exception {
        MvcResult boot = mvc.perform(get("/auth/bootstrap")).andReturn();
        Cookie flow = boot.getResponse().getCookie(AuthFlowService.COOKIE_NAME);
        assertThat(flow).isNotNull();
        assertThat(flow.isHttpOnly()).isTrue();
        assertThat(flow.getPath()).isEqualTo("/auth");
        assertThat(boot.getResponse().getHeader("Set-Cookie")).contains("SameSite=Lax");
        return new Browser(flow, body(boot));
    }

    private MvcResult postCall(String path, Browser browser, String csrf, Object payload) throws Exception {
        var request = post(path).cookie(browser.cookie()).contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(payload));
        if (csrf != null) request.header("X-CSRF-Token", csrf);
        return mvc.perform(request).andReturn();
    }

    private JsonNode body(MvcResult result) throws Exception {
        return json.readTree(result.getResponse().getContentAsString());
    }
}

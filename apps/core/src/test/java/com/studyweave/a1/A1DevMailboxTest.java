package com.studyweave.a1;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.util.Map;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * Dev-only simulated mailbox, enabled explicitly for browser-driven development.
 *
 * Two properties matter and both are asserted here: it answers the OTP for a
 * loopback caller, and it refuses everything else even when enabled.
 */
@SpringBootTest(classes = com.studyweave.a0.StudyweaveA0Application.class,
        properties = {
                "studyweave.a1.enabled=true",
                "studyweave.a1.simulated-mailbox-enabled=true",
                "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1",
                "studyweave.a1.resend-delay-seconds=0"
        })
@AutoConfigureMockMvc
class A1DevMailboxTest {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private ObjectMapper json;

    @Test
    void loopbackCallerCanReadTheCodeForBrowserDevelopment() throws Exception {
        String email = "dev-" + UUID.randomUUID().toString().substring(0, 8) + "@example.com";
        mvc.perform(post("/auth/email/challenges")
                        .contentType(org.springframework.http.MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(Map.of(
                                "email", email,
                                "purpose", "IDENTITY_DISCOVERY",
                                "request_key", UUID.randomUUID().toString().replace("-", "")))))
                .andReturn();

        MvcResult result = mvc.perform(get("/auth/dev/mailbox").param("email", email)).andReturn();
        assertThat(result.getResponse().getStatus()).isEqualTo(200);
        JsonNode body = json.readTree(result.getResponse().getContentAsString());
        assertThat(body.isArray()).isTrue();
        assertThat(body.get(0).get("code").asText()).matches("[0-9]{6}");
        assertThat(body.get(0).get("email").asText()).isEqualTo(email);
        assertThat(result.getResponse().getHeader("Cache-Control")).isEqualTo("no-store");
    }

    @Test
    void nonLoopbackCallerIsRefusedEvenWhenEnabled() throws Exception {
        MvcResult refused = mvc.perform(get("/auth/dev/mailbox")
                        .with(request -> {
                            request.setRemoteAddr("203.0.113.9");
                            return request;
                        }))
                .andReturn();
        assertThat(refused.getResponse().getStatus()).isEqualTo(403);
    }

    @Test
    void unknownAddressReturnsAnEmptyListNotAnError() throws Exception {
        MvcResult result = mvc.perform(get("/auth/dev/mailbox")
                .param("email", "nobody-" + UUID.randomUUID() + "@example.com")).andReturn();
        assertThat(result.getResponse().getStatus()).isEqualTo(200);
        assertThat(json.readTree(result.getResponse().getContentAsString()).isArray()).isTrue();
    }
}

package com.studyweave.a1;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * Audit C5-A1-03: the resend cooldown must actually reject a second issue inside
 * the window. The main integration test sets the delay to 0 so it can issue
 * repeatedly; this class deliberately uses the production default of 60s to
 * exercise the rejection path.
 *
 * It runs in its own Spring context because the property differs.
 */
@SpringBootTest(classes = com.studyweave.a0.StudyweaveA0Application.class,
        properties = {
                "studyweave.a1.enabled=true",
                "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1",
                "studyweave.a1.resend-delay-seconds=60"
        })
@AutoConfigureMockMvc
class A1ResendCooldownTest {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private ObjectMapper json;

    private static String requestKey() {
        return UUID.randomUUID().toString().replace("-", "");
    }

    private MvcResult issue(String email) throws Exception {
        Map<String, Object> req = new LinkedHashMap<>();
        req.put("email", email);
        req.put("purpose", "IDENTITY_DISCOVERY");
        req.put("request_key", requestKey());
        return mvc.perform(post("/auth/email/challenges")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json.writeValueAsString(req)))
                .andReturn();
    }

    @Test
    void secondIssueInsideCooldownIsRejected() throws Exception {
        String email = "cooldown-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";

        MvcResult first = issue(email);
        assertThat(first.getResponse().getStatus()).isEqualTo(202);

        MvcResult second = issue(email);
        assertThat(second.getResponse().getStatus())
                .as("a second issue within 60s must be rate limited").isEqualTo(429);
        JsonNode body = json.readTree(second.getResponse().getContentAsString());
        assertThat(body.get("code").asText()).isEqualTo("RESEND_TOO_SOON");
    }

    @Test
    void differentAddressesAreNotAffectedByEachOther() throws Exception {
        String a = "cool-a-" + UUID.randomUUID().toString().substring(0, 8) + "@example.com";
        String b = "cool-b-" + UUID.randomUUID().toString().substring(0, 8) + "@example.com";

        assertThat(issue(a).getResponse().getStatus()).isEqualTo(202);
        assertThat(issue(b).getResponse().getStatus())
                .as("the cooldown is per address, not global").isEqualTo(202);
    }

    /**
     * C5-R3-03: the cooldown read and the timestamp write must be one atomic
     * claim. Ten simultaneous issues for one address may admit exactly one;
     * the other nine must be rejected inside the same 60s window.
     */
    @Test
    void concurrentIssuesForOneAddressAdmitExactlyOne() throws Exception {
        String email = "race-cool-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        int callers = 10;
        java.util.concurrent.ExecutorService pool = java.util.concurrent.Executors.newFixedThreadPool(callers);
        java.util.concurrent.CountDownLatch start = new java.util.concurrent.CountDownLatch(1);
        java.util.List<java.util.concurrent.Future<Integer>> futures = new java.util.ArrayList<>();

        for (int i = 0; i < callers; i++) {
            futures.add(pool.submit(() -> {
                start.await();
                return issue(email).getResponse().getStatus();
            }));
        }
        start.countDown();

        int accepted = 0;
        int limited = 0;
        for (java.util.concurrent.Future<Integer> f : futures) {
            int status = f.get(30, java.util.concurrent.TimeUnit.SECONDS);
            if (status == 202) {
                accepted++;
            } else if (status == 429) {
                limited++;
            }
        }
        pool.shutdown();

        assertThat(accepted).as("only one concurrent issue may claim the cooldown").isEqualTo(1);
        assertThat(limited).as("the rest must be rejected").isEqualTo(9);
    }
}

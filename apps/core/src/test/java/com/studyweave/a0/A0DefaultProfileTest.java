package com.studyweave.a0;

import com.studyweave.a1.AuthService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ApplicationContext;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * Audit C5-A1-04: with no a1 profile the application must behave exactly like
 * A0 — no A1 beans, no A1 routes. This test deliberately runs with default
 * configuration, the opposite of {@code A1FlowIntegrationTest}.
 *
 * It also proves the A1 slice is opt-in rather than always-on, which is what the
 * audit asked for: "候选路由与 DDL 随默认 A0 启动生效" must not happen.
 */
// A0 tests assert the A0 surface only (health, 404, no A1 beans). They do not
// need schema migration, and running Flyway here would collide with the A1
// migration history in the shared isolated database.
@SpringBootTest(classes = StudyweaveA0Application.class,
        properties = "spring.flyway.enabled=false")
@AutoConfigureMockMvc
class A0DefaultProfileTest {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private ApplicationContext context;

    @Test
    void noA1BeansAreRegisteredByDefault() {
        assertThat(context.getBeanNamesForType(AuthService.class))
                .as("AuthService must not exist without studyweave.a1.enabled=true")
                .isEmpty();
    }

    @Test
    void a1RoutesReturn404ByDefault() throws Exception {
        MvcResult bootstrap = mvc.perform(get("/auth/bootstrap")).andReturn();
        assertThat(bootstrap.getResponse().getStatus()).isEqualTo(404);

        MvcResult register = mvc.perform(post("/auth/register")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{}"))
                .andReturn();
        assertThat(register.getResponse().getStatus()).isEqualTo(404);
    }

    @Test
    void a0HealthStillWorks() throws Exception {
        MvcResult readiness = mvc.perform(get("/actuator/health/readiness")).andReturn();
        assertThat(readiness.getResponse().getStatus()).isEqualTo(200);
        assertThat(readiness.getResponse().getContentAsString()).contains("UP");
    }
}

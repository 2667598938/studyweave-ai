package com.studyweave.plan;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.studyweave.a1.SimulatedEmailSender;
import jakarta.servlet.http.Cookie;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestMethodOrder;
import org.junit.jupiter.api.MethodOrderer;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * PLAN-01 / PLAN-04 against the real Core + MySQL: goal with a caller-chosen
 * exam year, a daily task, completion evidence, the overview and the heatmap.
 *
 * Every assertion names the behaviour it protects; this test produces evidence
 * and does not mark any acceptance row as passed.
 */
@SpringBootTest(classes = com.studyweave.a0.StudyweaveA0Application.class,
        properties = {
                "studyweave.a1.enabled=true",
                "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1",
                "studyweave.a1.resend-delay-seconds=0"
        })
@AutoConfigureMockMvc
@org.springframework.context.annotation.Import(com.studyweave.a1.AuthBrowserTestConfiguration.class)
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class PlanFlowIntegrationTest {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private ObjectMapper json;

    @Autowired
    private SimulatedEmailSender mail;

    private JsonNode body(MvcResult result) throws Exception {
        return json.readTree(result.getResponse().getContentAsString());
    }

    private static String key() {
        return UUID.randomUUID().toString().replace("-", "");
    }

    private String csrf() throws Exception {
        return body(mvc.perform(get("/auth/bootstrap")).andReturn()).get("csrf_token").asText();
    }

    /** Register a fresh account through the real flow and return its session cookie. */
    private String signUp() throws Exception {
        String email = "plan-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        MvcResult boot = mvc.perform(get("/auth/bootstrap")).andReturn();
        JsonNode bootBody = body(boot);
        String csrf = bootBody.get("csrf_token").asText();

        Map<String, Object> issue = new LinkedHashMap<>();
        issue.put("email", email);
        issue.put("purpose", "IDENTITY_DISCOVERY");
        issue.put("request_key", key());
        String challenge = body(mvc.perform(post("/auth/email/challenges")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(issue))).andReturn())
                .get("challenge_id").asText();

        Map<String, Object> verify = Map.of("code", mail.latest(email).code(), "request_key", key());
        String proof = body(mvc.perform(post("/auth/email/challenges/" + challenge + "/verify")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(verify))).andReturn())
                .get("proof_ref").asText();

        Map<String, Object> register = new LinkedHashMap<>();
        register.put("proof_ref", proof);
        register.put("terms_version", bootBody.get("terms_version").asText());
        register.put("privacy_notice_version", bootBody.get("privacy_notice_version").asText());
        register.put("confirm_create", true);
        register.put("request_key", key());
        MvcResult created = mvc.perform(post("/auth/register")
                .header("X-CSRF-Token", csrf)
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(register))).andReturn();
        assertThat(created.getResponse().getStatus()).isEqualTo(201);

        // Registration deliberately mints no session: authenticate explicitly.
        Map<String, Object> issue2 = new LinkedHashMap<>();
        issue2.put("email", email);
        issue2.put("purpose", "IDENTITY_DISCOVERY");
        issue2.put("request_key", key());
        String challenge2 = body(mvc.perform(post("/auth/email/challenges")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(issue2))).andReturn())
                .get("challenge_id").asText();
        Map<String, Object> verify2 = Map.of("code", mail.latest(email).code(), "request_key", key());
        String proof2 = body(mvc.perform(post("/auth/email/challenges/" + challenge2 + "/verify")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(verify2))).andReturn())
                .get("proof_ref").asText();
        MvcResult login = mvc.perform(post("/auth/login")
                .header("X-CSRF-Token", csrf())
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(Map.of(
                        "proof_ref", proof2, "keep_signed_in", false, "request_key", key()))))
                .andReturn();
        assertThat(login.getResponse().getStatus()).isEqualTo(200);
        String setCookie = login.getResponse().getHeader("Set-Cookie");
        assertThat(setCookie).isNotNull();
        return setCookie.split(";", 2)[0].substring(setCookie.indexOf('=') + 1);
    }

    private MvcResult postPlan(String path, String cookie, String csrf, Map<String, Object> payload)
            throws Exception {
        var request = post(path).contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(payload));
        if (cookie != null) {
            request = request.cookie(new Cookie("sw_a1_session", cookie));
        }
        if (csrf != null) {
            request = request.header("X-CSRF-Token", csrf);
        }
        return mvc.perform(request).andReturn();
    }

    @Test
    void goalTaskCompletionAndOverviewWorkEndToEnd() throws Exception {
        String cookie = signUp();
        int year = LocalDate.now(ZoneOffset.UTC).getYear() + 1;

        Map<String, Object> goal = new LinkedHashMap<>();
        goal.put("title", "2027 考研上岸");
        goal.put("exam_name", "全国硕士研究生招生考试");
        goal.put("exam_year", year);
        goal.put("exam_date", year + "-12-25");
        goal.put("target_score", 380);
        goal.put("weekly_hours", 30);
        goal.put("request_key", key());
        MvcResult createdGoal = postPlan("/plan/goals", cookie, csrf(), goal);
        assertThat(createdGoal.getResponse().getStatus()).isEqualTo(201);
        JsonNode goalBody = body(createdGoal);
        assertThat(goalBody.get("goal_id").asText()).matches("^[0-7][0-9A-HJKMNP-TV-Z]{25}$");
        assertThat(goalBody.get("exam_year").asInt()).isEqualTo(year);
        assertThat(goalBody.get("status").asText()).isEqualTo("ACTIVE");
        assertThat(goalBody.get("days_to_exam").asLong()).isPositive();
        String goalId = goalBody.get("goal_id").asText();

        // A retried create returns the same goal instead of a duplicate.
        MvcResult replayed = postPlan("/plan/goals", cookie, csrf(), goal);
        assertThat(replayed.getResponse().getStatus()).isEqualTo(201);
        assertThat(body(replayed).get("goal_id").asText()).isEqualTo(goalId);

        LocalDate today = LocalDate.now(ZoneOffset.UTC);
        Map<String, Object> task = new LinkedHashMap<>();
        task.put("title", "高数 · 线代特征值专题");
        task.put("subject", "数学");
        task.put("due_date", today.toString());
        task.put("planned_minutes", 90);
        task.put("request_key", key());
        MvcResult createdTask = postPlan("/plan/goals/" + goalId + "/tasks", cookie, csrf(), task);
        assertThat(createdTask.getResponse().getStatus()).isEqualTo(201);
        String taskId = body(createdTask).get("task_id").asText();
        assertThat(body(createdTask).get("state").asText()).isEqualTo("TODO");

        // Overview before completion: empty state for today, one active goal.
        MvcResult before = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        assertThat(before.getResponse().getStatus()).isEqualTo(200);
        JsonNode overview = body(before);
        assertThat(overview.get("goals").size()).isEqualTo(1);
        assertThat(overview.get("today").get("tasks").size()).isEqualTo(1);
        assertThat(overview.get("stats").get("completed_tasks").asLong()).isZero();
        assertThat(overview.get("heatmap").size()).isEqualTo(28);

        // Completion records the focused time as evidence.
        MvcResult done = postPlan("/plan/tasks/" + taskId + "/complete", cookie, csrf(),
                Map.of("spent_seconds", 5400, "request_key", key()));
        assertThat(done.getResponse().getStatus()).isEqualTo(200);
        JsonNode doneBody = body(done);
        assertThat(doneBody.get("state").asText()).isEqualTo("DONE");
        assertThat(doneBody.get("spent_seconds").asInt()).isEqualTo(5400);
        assertThat(doneBody.get("completed_at").isNull()).isFalse();

        MvcResult again = postPlan("/plan/tasks/" + taskId + "/complete", cookie, csrf(),
                Map.of("spent_seconds", 60, "request_key", key()));
        assertThat(again.getResponse().getStatus()).isEqualTo(409);
        assertThat(body(again).get("code").asText()).isEqualTo("TASK_ALREADY_DONE");

        MvcResult after = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        JsonNode stats = body(after).get("stats");
        assertThat(stats.get("completed_tasks").asLong()).isEqualTo(1);
        assertThat(stats.get("total_minutes").asLong()).isEqualTo(90);
        assertThat(stats.get("streak_days").asInt()).isEqualTo(1);
        JsonNode lastCell = body(after).get("heatmap").get(27);
        assertThat(lastCell.get("date").asText()).isEqualTo(today.toString());
        assertThat(lastCell.get("completed_tasks").asInt()).isEqualTo(1);
        assertThat(lastCell.get("minutes").asInt()).isEqualTo(90);
    }

    @Test
    void unauthenticatedAndMissingCsrfAreRefused() throws Exception {
        MvcResult anonymous = mvc.perform(get("/plan/overview")).andReturn();
        assertThat(anonymous.getResponse().getStatus()).isEqualTo(401);
        assertThat(body(anonymous).get("code").asText()).isEqualTo("NOT_AUTHENTICATED");

        String cookie = signUp();
        MvcResult noCsrf = postPlan("/plan/goals", cookie, null, Map.of(
                "title", "无令牌", "exam_name", "考研", "exam_year", 2027,
                "weekly_hours", 10, "request_key", key()));
        assertThat(noCsrf.getResponse().getStatus()).isEqualTo(403);
        assertThat(body(noCsrf).get("code").asText()).isEqualTo("CSRF_REQUIRED");
    }

    @Test
    void oneAccountCannotSeeOrCompleteAnotherAccountsTask() throws Exception {
        String owner = signUp();
        String intruder = signUp();

        Map<String, Object> goal = new LinkedHashMap<>();
        goal.put("title", "机密计划");
        goal.put("exam_name", "考研");
        goal.put("exam_year", 2027);
        goal.put("weekly_hours", 12);
        goal.put("request_key", key());
        String goalId = body(postPlan("/plan/goals", owner, csrf(), goal)).get("goal_id").asText();

        Map<String, Object> task = new LinkedHashMap<>();
        task.put("title", "私有任务");
        task.put("subject", "英语");
        task.put("due_date", LocalDate.now(ZoneOffset.UTC).toString());
        task.put("planned_minutes", 45);
        task.put("request_key", key());
        String taskId = body(postPlan("/plan/goals/" + goalId + "/tasks", owner, csrf(), task))
                .get("task_id").asText();

        // The intruder sees no goal and no task.
        MvcResult overview = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", intruder))).andReturn();
        assertThat(body(overview).get("goals").size()).isZero();
        assertThat(body(overview).get("today").get("tasks").size()).isZero();

        MvcResult foreignComplete = postPlan("/plan/tasks/" + taskId + "/complete", intruder, csrf(),
                Map.of("spent_seconds", 60, "request_key", key()));
        assertThat(foreignComplete.getResponse().getStatus()).isEqualTo(404);
        assertThat(body(foreignComplete).get("code").asText()).isEqualTo("TASK_NOT_FOUND");

        MvcResult foreignTask = postPlan("/plan/goals/" + goalId + "/tasks", intruder, csrf(),
                Map.of("title", "越权任务", "subject", "数学",
                        "due_date", LocalDate.now(ZoneOffset.UTC).toString(),
                        "planned_minutes", 30, "request_key", key()));
        assertThat(foreignTask.getResponse().getStatus()).isEqualTo(404);
        assertThat(body(foreignTask).get("code").asText()).isEqualTo("GOAL_NOT_FOUND");
    }

    @Test
    void invalidInputIsRejectedWithoutCreatingRows() throws Exception {
        String cookie = signUp();
        List<Map<String, Object>> invalid = List.of(
                Map.of("title", "缺少年份", "exam_name", "考研", "weekly_hours", 10,
                        "request_key", key()),
                Map.of("title", "非法年份", "exam_name", "考研", "exam_year", 1999,
                        "weekly_hours", 10, "request_key", key()),
                Map.of("title", "周计划超限", "exam_name", "考研", "exam_year", 2027,
                        "weekly_hours", 300, "request_key", key()),
                Map.of("title", "日期与年份不符", "exam_name", "考研", "exam_year", 2027,
                        "exam_date", "2028-01-01", "weekly_hours", 10, "request_key", key()));
        for (Map<String, Object> payload : invalid) {
            MvcResult result = postPlan("/plan/goals", cookie, csrf(), payload);
            assertThat(result.getResponse().getStatus())
                    .as("payload %s must be refused", payload.get("title"))
                    .isEqualTo(400);
            assertThat(body(result).get("code").asText()).isEqualTo("INVALID_REQUEST");
        }
        MvcResult overview = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        assertThat(body(overview).get("goals").size()).isZero();
    }
}

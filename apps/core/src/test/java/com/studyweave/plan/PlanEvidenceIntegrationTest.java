package com.studyweave.plan;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.studyweave.a1.AuthService;
import com.studyweave.a1.SimulatedEmailSender;
import jakarta.servlet.http.Cookie;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DataSourceUtils;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicBoolean;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * C5-R8 PLAN evidence/idempotency regression tests.
 *
 * These exercise the real Core + database path (not a service mock):
 *  - R8-10: same request key with a different body/task is a 409; identical
 *    retry replays the original result; concurrent same-key requests produce
 *    one effect; two keys racing the same task produce one completion;
 *  - R8-01: a TIMER segment can bind to exactly one task; reusing it on another
 *    task is rejected; MANUAL declarations cannot smuggle a segment id;
 *  - R8-14: seconds are aggregated before division so two 30-second records
 *    are not reported as 0 seconds in the day/heatmap raw totals.
 */
@SpringBootTest(classes = com.studyweave.a0.StudyweaveA0Application.class,
        properties = {
                "studyweave.a1.enabled=true",
                "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1",
                "studyweave.a1.resend-delay-seconds=0"
        })
@AutoConfigureMockMvc
@org.springframework.context.annotation.Import(com.studyweave.a1.AuthBrowserTestConfiguration.class)
class PlanEvidenceIntegrationTest {

    @Autowired
    private MockMvc mvc;
    @Autowired
    private ObjectMapper json;
    @Autowired
    private SimulatedEmailSender mail;
    @Autowired
    private PlanService plan;
    @Autowired
    private JdbcTemplate database;
    @Autowired
    private AuthService auth;
    @Autowired
    private PlatformTransactionManager transactions;

    private JsonNode body(MvcResult result) throws Exception {
        return json.readTree(result.getResponse().getContentAsString());
    }

    private static String key() {
        return UUID.randomUUID().toString().replace("-", "");
    }

    private String csrf() throws Exception {
        return body(mvc.perform(get("/auth/bootstrap")).andReturn()).get("csrf_token").asText();
    }

    private String signUp() throws Exception {
        String email = "r8-" + UUID.randomUUID().toString().substring(0, 10) + "@example.com";
        JsonNode boot = body(mvc.perform(get("/auth/bootstrap")).andReturn());
        String csrf = boot.get("csrf_token").asText();

        Map<String, Object> issue = Map.of("email", email, "purpose", "IDENTITY_DISCOVERY",
                "request_key", key());
        String challenge = body(mvc.perform(post("/auth/email/challenges")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(issue))).andReturn()).get("challenge_id").asText();
        String proof = body(mvc.perform(post("/auth/email/challenges/" + challenge + "/verify")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(Map.of("code", mail.latest(email).code(),
                        "request_key", key())))).andReturn()).get("proof_ref").asText();

        Map<String, Object> register = new LinkedHashMap<>();
        register.put("proof_ref", proof);
        register.put("terms_version", boot.get("terms_version").asText());
        register.put("privacy_notice_version", boot.get("privacy_notice_version").asText());
        register.put("confirm_create", true);
        register.put("request_key", key());
        assertThat(mvc.perform(post("/auth/register").header("X-CSRF-Token", csrf)
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(register))).andReturn()
                .getResponse().getStatus()).isEqualTo(201);

        Map<String, Object> issue2 = Map.of("email", email, "purpose", "IDENTITY_DISCOVERY",
                "request_key", key());
        String challenge2 = body(mvc.perform(post("/auth/email/challenges")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(issue2))).andReturn()).get("challenge_id").asText();
        String proof2 = body(mvc.perform(post("/auth/email/challenges/" + challenge2 + "/verify")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(Map.of("code", mail.latest(email).code(),
                        "request_key", key())))).andReturn()).get("proof_ref").asText();
        MvcResult login = mvc.perform(post("/auth/login")
                .header("X-CSRF-Token", csrf())
                .contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(Map.of(
                        "proof_ref", proof2, "keep_signed_in", false, "request_key", key()))))
                .andReturn();
        assertThat(login.getResponse().getStatus()).isEqualTo(200);
        String setCookie = login.getResponse().getHeader("Set-Cookie");
        return setCookie.split(";", 2)[0].substring(setCookie.indexOf('=') + 1);
    }

    private MvcResult postPlan(String path, String cookie, String csrf, Map<String, Object> payload)
            throws Exception {
        var request = post(path).contentType(MediaType.APPLICATION_JSON)
                .content(json.writeValueAsString(payload))
                .cookie(new Cookie("sw_a1_session", cookie));
        if (csrf != null) request = request.header("X-CSRF-Token", csrf);
        return mvc.perform(request).andReturn();
    }

    private String createGoal(String cookie) throws Exception {
        int year = LocalDate.now(ZoneOffset.UTC).getYear() + 1;
        Map<String, Object> goal = new LinkedHashMap<>();
        goal.put("title", "R8 证据目标");
        goal.put("exam_name", "考研");
        goal.put("exam_year", year);
        goal.put("weekly_hours", 20);
        goal.put("request_key", key());
        MvcResult result = postPlan("/plan/goals", cookie, csrf(), goal);
        assertThat(result.getResponse().getStatus()).isEqualTo(201);
        return body(result).get("goal_id").asText();
    }

    private String createTask(String cookie, String goalId, String title) throws Exception {
        return createTask(cookie, goalId, title, LocalDate.now(ZoneOffset.UTC));
    }

    private String createTask(String cookie, String goalId, String title, LocalDate dueDate) throws Exception {
        Map<String, Object> task = new LinkedHashMap<>();
        task.put("title", title);
        task.put("subject", "数学");
        task.put("due_date", dueDate.toString());
        task.put("planned_minutes", 30);
        task.put("request_key", key());
        MvcResult result = postPlan("/plan/goals/" + goalId + "/tasks", cookie, csrf(), task);
        assertThat(result.getResponse().getStatus()).isEqualTo(201);
        return body(result).get("task_id").asText();
    }

    private Map<String, Object> completePayload(int seconds, String requestKey,
                                                String source, String segmentId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("spent_seconds", seconds);
        payload.put("request_key", requestKey);
        if (source != null) payload.put("source", source);
        if (segmentId != null) payload.put("segment_id", segmentId);
        return payload;
    }

    @Test
    void sameKeyWithDifferentBodyOrTaskIsRejectedAndIdenticalRetryReplays() throws Exception {
        String cookie = signUp();
        String goalId = createGoal(cookie);
        String taskA = createTask(cookie, goalId, "任务 A");
        String taskB = createTask(cookie, goalId, "任务 B");

        String requestKey = key();
        MvcResult first = postPlan("/plan/tasks/" + taskA + "/complete", cookie, csrf(),
                completePayload(120, requestKey, "MANUAL", null));
        assertThat(first.getResponse().getStatus()).isEqualTo(200);
        assertThat(body(first).get("spent_seconds").asInt()).isEqualTo(120);

        // Same key + same body + same task: original result, no second effect.
        MvcResult replay = postPlan("/plan/tasks/" + taskA + "/complete", cookie, csrf(),
                completePayload(120, requestKey, "MANUAL", null));
        assertThat(replay.getResponse().getStatus()).isEqualTo(200);
        assertThat(body(replay).get("task_id").asText()).isEqualTo(taskA);

        // Same key + different seconds: conflict.
        MvcResult differentSeconds = postPlan("/plan/tasks/" + taskA + "/complete", cookie, csrf(),
                completePayload(121, requestKey, "MANUAL", null));
        assertThat(differentSeconds.getResponse().getStatus()).isEqualTo(409);
        assertThat(body(differentSeconds).get("code").asText()).isEqualTo("REQUEST_KEY_REUSED");

        // Same key + different task: conflict, and task B stays TODO.
        MvcResult differentTask = postPlan("/plan/tasks/" + taskB + "/complete", cookie, csrf(),
                completePayload(120, requestKey, "MANUAL", null));
        assertThat(differentTask.getResponse().getStatus()).isEqualTo(409);
        assertThat(body(differentTask).get("code").asText()).isEqualTo("REQUEST_KEY_REUSED");

        MvcResult overview = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        for (JsonNode task : body(overview).get("today").get("tasks")) {
            if (task.get("task_id").asText().equals(taskB)) {
                assertThat(task.get("state").asText()).isEqualTo("TODO");
            }
        }
    }

    @Test
    void timerSegmentBindsToExactlyOneTaskAndCannotBeReused() throws Exception {
        String cookie = signUp();
        String goalId = createGoal(cookie);
        String taskA = createTask(cookie, goalId, "计时任务 A");
        String taskB = createTask(cookie, goalId, "计时任务 B");
        String segment = UUID.randomUUID().toString();

        MvcResult first = postPlan("/plan/tasks/" + taskA + "/complete", cookie, csrf(),
                completePayload(3, key(), "TIMER", segment));
        assertThat(first.getResponse().getStatus()).isEqualTo(200);
        assertThat(body(first).get("spent_seconds").asInt())
                .as("3 seconds must persist exactly, never round to 60")
                .isEqualTo(3);

        // Same segment, different task: rejected.
        MvcResult reuse = postPlan("/plan/tasks/" + taskB + "/complete", cookie, csrf(),
                completePayload(3, key(), "TIMER", segment));
        assertThat(reuse.getResponse().getStatus()).isEqualTo(409);
        assertThat(body(reuse).get("code").asText()).isEqualTo("SEGMENT_ALREADY_CONSUMED");

        // Same segment replayed with its ORIGINAL key/task/body returns the
        // original success (unknown-outcome recovery).
        String originalKey = key();
        String segment2 = UUID.randomUUID().toString();
        MvcResult created = postPlan("/plan/tasks/" + taskB + "/complete", cookie, csrf(),
                completePayload(17, originalKey, "TIMER", segment2));
        assertThat(created.getResponse().getStatus())
                .as("create on taskB: %s", created.getResponse().getContentAsString())
                .isEqualTo(200);
        MvcResult recovered = postPlan("/plan/tasks/" + taskB + "/complete", cookie, csrf(),
                completePayload(17, originalKey, "TIMER", segment2));
        assertThat(recovered.getResponse().getStatus()).isEqualTo(200);
        assertThat(body(recovered).get("spent_seconds").asInt()).isEqualTo(17);

        // MANUAL must not carry a segment id.
        String taskC = createTask(cookie, goalId, "手工任务 C");
        MvcResult manualWithSegment = postPlan("/plan/tasks/" + taskC + "/complete", cookie, csrf(),
                completePayload(60, key(), "MANUAL", segment2));
        assertThat(manualWithSegment.getResponse().getStatus()).isEqualTo(400);
        assertThat(body(manualWithSegment).get("code").asText()).isEqualTo("INVALID_REQUEST");
    }

    @Test
    void twoDifferentKeysRacingTheSameTaskProduceOneCompletion() throws Exception {
        String cookie = signUp();
        String goalId = createGoal(cookie);
        String taskId = createTask(cookie, goalId, "并发任务");
        ExecutorService pool = Executors.newFixedThreadPool(2);
        try {
            Callable<Integer> attempt = () -> postPlan("/plan/tasks/" + taskId + "/complete",
                    cookie, csrf(), completePayload(90, key(), "MANUAL", null))
                    .getResponse().getStatus();
            List<Future<Integer>> results = new ArrayList<>();
            results.add(pool.submit(attempt));
            results.add(pool.submit(attempt));
            List<Integer> statuses = List.of(results.get(0).get(), results.get(1).get());
            long ok = statuses.stream().filter(s -> s == 200).count();
            long conflict = statuses.stream().filter(s -> s == 409).count();
            assertThat(ok).as("exactly one completion wins: %s", statuses).isEqualTo(1);
            assertThat(conflict).isEqualTo(1);
        } finally {
            pool.shutdownNow();
        }

        MvcResult overview = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        JsonNode stats = body(overview).get("stats");
        assertThat(stats.get("completed_tasks").asLong()).isEqualTo(1);
        assertThat(stats.get("total_seconds").asLong()).isEqualTo(90);
    }

    @Test
    void secondsAreAggregatedBeforeMinuteDivision() throws Exception {
        String cookie = signUp();
        String goalId = createGoal(cookie);
        String taskA = createTask(cookie, goalId, "30 秒 A");
        String taskB = createTask(cookie, goalId, "30 秒 B");

        assertThat(postPlan("/plan/tasks/" + taskA + "/complete", cookie, csrf(),
                completePayload(30, key(), "MANUAL", null)).getResponse().getStatus()).isEqualTo(200);
        assertThat(postPlan("/plan/tasks/" + taskB + "/complete", cookie, csrf(),
                completePayload(30, key(), "MANUAL", null)).getResponse().getStatus()).isEqualTo(200);

        MvcResult overview = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        JsonNode root = body(overview);
        assertThat(root.get("today").get("completed_seconds").asLong())
                .as("two 30s records sum to 60s before any minute rounding").isEqualTo(60);
        JsonNode lastCell = root.get("heatmap").get(27);
        assertThat(lastCell.get("seconds").asLong()).isEqualTo(60);
        assertThat(root.get("stats").get("total_seconds").asLong()).isEqualTo(60);
    }

    @Test
    void overviewValidatesAndReportsExplicitTimezone() throws Exception {
        String cookie = signUp();

        MvcResult fallback = mvc.perform(get("/plan/overview")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        assertThat(fallback.getResponse().getStatus()).isEqualTo(200);
        assertThat(body(fallback).get("timezone").asText()).isEqualTo("UTC");
        assertThat(body(fallback).get("timezone_confirmed").asBoolean()).isFalse();
        assertThat(body(fallback).get("date_basis").asText()).isEqualTo("PLAN_DUE_DATE");

        MvcResult valid = mvc.perform(get("/plan/overview")
                .param("timezone", "Asia/Shanghai")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        assertThat(valid.getResponse().getStatus()).isEqualTo(200);
        assertThat(body(valid).get("timezone").asText()).isEqualTo("Asia/Shanghai");
        assertThat(body(valid).get("timezone_confirmed").asBoolean()).isTrue();

        MvcResult invalid = mvc.perform(get("/plan/overview")
                .param("timezone", "Not/AZone")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn();
        assertThat(invalid.getResponse().getStatus()).isEqualTo(400);
        assertThat(body(invalid).get("code").asText()).isEqualTo("INVALID_TIMEZONE");
    }

    @Test
    void capacityPreviewRequiresSessionAndReturnsDeterministicNetMinutes() throws Exception {
        String payload = json.writeValueAsString(Map.of(
                "days", List.of(Map.of(
                        "date", "2026-12-07",
                        "available", List.of(
                                Map.of("start", "09:00", "end", "12:00"),
                                Map.of("start", "10:00", "end", "13:00")),
                        "occupied", List.of(Map.of("start", "10:00", "end", "11:30")),
                        "daily_limit_minutes", 180)),
                "weekly_limit_minutes", 600,
                "requested_minutes", 200));

        MvcResult anonymous = mvc.perform(post("/plan/capacity/preview")
                .contentType(MediaType.APPLICATION_JSON).content(payload)).andReturn();
        assertThat(anonymous.getResponse().getStatus()).isEqualTo(401);

        String cookie = signUp();
        MvcResult result = mvc.perform(post("/plan/capacity/preview")
                .cookie(new Cookie("sw_a1_session", cookie))
                .contentType(MediaType.APPLICATION_JSON).content(payload)).andReturn();
        assertThat(result.getResponse().getStatus()).isEqualTo(200);
        JsonNode root = body(result);
        JsonNode day = root.get("days").get(0);
        assertThat(day.get("gross_available_minutes").asInt()).isEqualTo(240);
        assertThat(day.get("occupied_minutes").asInt()).isEqualTo(90);
        assertThat(day.get("net_minutes").asInt()).isEqualTo(150);
        assertThat(day.get("concrete_windows").asBoolean()).isTrue();
        assertThat(root.get("unscheduled_minutes").asInt()).isEqualTo(50);
        assertThat(root.get("complete").asBoolean()).isTrue();

        // R9-01: duplicate dates are rejected at the HTTP boundary, not double counted.
        String duplicatePayload = json.writeValueAsString(Map.of(
                "days", List.of(
                        Map.of("date", "2026-12-07",
                                "available", List.of(Map.of("start", "09:00", "end", "12:00"))),
                        Map.of("date", "2026-12-07",
                                "available", List.of(Map.of("start", "09:00", "end", "12:00")))),
                "requested_minutes", 0));
        MvcResult duplicate = mvc.perform(post("/plan/capacity/preview")
                .cookie(new Cookie("sw_a1_session", cookie))
                .contentType(MediaType.APPLICATION_JSON).content(duplicatePayload)).andReturn();
        assertThat(duplicate.getResponse().getStatus()).isEqualTo(400);
        assertThat(body(duplicate).get("code").asText()).isEqualTo("INVALID_REQUEST");
    }

    @Test
    void capacityPreviewAppliesWeeklyCapsAndAcceptsEndOfDayOnFinalDate() throws Exception {
        List<Map<String, Object>> days = new ArrayList<>();
        for (int day = 7; day <= 13; day++) {
            days.add(Map.of("date", "2026-12-%02d".formatted(day), "daily_budget_minutes", 60));
        }
        days.add(Map.of("date", "2026-12-14",
                "available", List.of(Map.of("start", "23:00", "end", "00:00")),
                "occupied", List.of(Map.of("start", "23:45", "end", "00:00"))));
        String payload = json.writeValueAsString(Map.of(
                "days", days, "weekly_limit_minutes", 120, "requested_minutes", 180));

        MvcResult result = mvc.perform(post("/plan/capacity/preview")
                .cookie(new Cookie("sw_a1_session", signUp()))
                .contentType(MediaType.APPLICATION_JSON).content(payload)).andReturn();

        assertThat(result.getResponse().getStatus()).isEqualTo(200);
        JsonNode response = body(result);
        assertThat(response.get("net_minutes").asInt()).isEqualTo(165);
        assertThat(response.get("unscheduled_minutes").asInt()).isEqualTo(15);
        assertThat(response.get("weeks").size()).isEqualTo(2);
        assertThat(response.at("/weeks/0/net_minutes").asInt()).isEqualTo(120);
        assertThat(response.at("/weeks/1/from").asText()).isEqualTo("2026-12-14");
        assertThat(response.at("/weeks/1/net_minutes").asInt()).isEqualTo(45);
        assertThat(response.at("/days/7/occupied_minutes").asInt()).isEqualTo(15);
    }

    @Test
    void reportTimezoneRequiresUserConfirmationAndVersionsOnlyChanges() throws Exception {
        String cookie = signUp();
        String path = "/plan/reporting-timezone";
        Map<String, Object> shanghai = Map.of("timezone", "Asia/Shanghai");
        assertThat(postPlan(path, cookie, null, shanghai).getResponse().getStatus()).isEqualTo(403);
        assertThat(postPlan(path, cookie, csrf(), Map.of("timezone", "+08:00")).getResponse().getStatus())
                .isEqualTo(400);
        assertThat(postPlan(path, cookie, csrf(), shanghai).getResponse().getStatus()).isEqualTo(204);
        assertThat(postPlan(path, cookie, csrf(), shanghai).getResponse().getStatus()).isEqualTo(204);

        JsonNode persisted = body(mvc.perform(get("/plan/overview").cookie(new Cookie("sw_a1_session", cookie))).andReturn());
        assertThat(persisted.get("timezone").asText()).isEqualTo("Asia/Shanghai");
        assertThat(persisted.get("timezone_version").asLong()).isEqualTo(1);
        assertThat(persisted.get("timezone_confirmed").asBoolean()).isTrue();

        JsonNode projection = body(mvc.perform(get("/plan/overview").param("timezone", "America/New_York")
                .cookie(new Cookie("sw_a1_session", cookie))).andReturn());
        assertThat(projection.get("timezone").asText()).isEqualTo("America/New_York");
        assertThat(projection.get("timezone_version").isNull()).isTrue();
        assertThat(body(mvc.perform(get("/plan/overview").cookie(new Cookie("sw_a1_session", cookie))).andReturn())
                .get("timezone").asText()).isEqualTo("Asia/Shanghai");

        assertThat(postPlan(path, cookie, csrf(), Map.of("timezone", "America/New_York"))
                .getResponse().getStatus()).isEqualTo(204);
        var selected = plan.overview(cookie);
        assertThat(selected.timezone()).isEqualTo("America/New_York");
        assertThat(selected.timezoneVersion()).isEqualTo(2);
        assertThat(plan.overview(signUp()).timezoneConfirmed()).isFalse();
    }

    @Test
    void completionActivityFollowsShanghaiMidnightWithoutReclassifyingPlanOrStudyEvidence() throws Exception {
        String cookie = signUp();
        String goal = createGoal(cookie);
        LocalDate localToday = LocalDate.of(2026, 12, 6);
        String backlog = completeAt(cookie, goal, localToday.minusDays(3), "2026-12-05T16:01:00Z", 25);
        String early = completeAt(cookie, goal, localToday.plusDays(2), "2026-12-05T16:19:00Z", 35);
        String scheduledToday = completeAt(cookie, goal, localToday, "2026-12-05T15:59:59Z", 60);
        Instant at = Instant.parse("2026-12-05T16:45:00Z");

        var shanghai = plan.overview(cookie, "Asia/Shanghai", at);
        assertThat(shanghai.serverDate()).isEqualTo(localToday);
        assertThat(shanghai.today().tasks()).extracting(PlanDtos.TaskResponse::taskId).containsExactly(scheduledToday);
        assertThat(shanghai.completionActivity().completedToday()).isEqualTo(2);
        assertThat(shanghai.completionActivity().streakDays()).isEqualTo(2);
        assertThat(completionsOn(shanghai, localToday.minusDays(1))).isEqualTo(1);
        assertThat(completionsOn(shanghai, localToday.minusDays(3))).isZero();
        assertThat(plan.tasksForDay(cookie, localToday.minusDays(3)))
                .extracting(PlanDtos.TaskResponse::taskId).containsExactly(backlog);
        assertThat(plan.tasksForDay(cookie, localToday.plusDays(2)))
                .extracting(PlanDtos.TaskResponse::taskId).containsExactly(early);
        assertThat(shanghai.studyEvidenceDates().dateBasis()).isEqualTo("OCCURRENCE_DATE_UNKNOWN");
        assertThat(shanghai.studyEvidenceDates().undatedReportedSeconds()).isEqualTo(120);

        var newYork = plan.overview(cookie, "America/New_York", at);
        assertThat(newYork.serverDate()).isEqualTo(localToday.minusDays(1));
        assertThat(newYork.today().tasks()).isEmpty();
        assertThat(newYork.completionActivity().completedToday()).isEqualTo(3);
        assertThat(newYork.completionActivity().streakDays()).isEqualTo(1);
        assertThat(newYork.studyEvidenceDates()).isEqualTo(shanghai.studyEvidenceDates());
    }

    @Test
    void completionActivityDoesNotLoseTheRepeatedHourAtDaylightSavingEnd() throws Exception {
        String cookie = signUp();
        String goal = createGoal(cookie);
        LocalDate sunday = LocalDate.of(2026, 11, 1);
        completeAt(cookie, goal, sunday, "2026-11-01T05:30:00Z", 60);
        completeAt(cookie, goal, sunday, "2026-11-01T06:30:00Z", 60);
        completeAt(cookie, goal, sunday, "2026-11-02T04:59:59Z", 60);
        completeAt(cookie, goal, sunday, "2026-11-02T05:00:00Z", 60);
        completeAt(cookie, goal, sunday, "2026-11-02T05:45:00Z", 60);

        var report = plan.overview(cookie, "America/New_York", Instant.parse("2026-11-02T05:30:00Z"));
        assertThat(completionsOn(report, sunday)).isEqualTo(3);
        assertThat(report.completionActivity().completedToday()).isEqualTo(1);
    }

    private String completeAt(String cookie, String goal, LocalDate due, String instant, int seconds) throws Exception {
        String task = createTask(cookie, goal, "日期口径回归", due);
        MvcResult result = postPlan("/plan/tasks/" + task + "/complete", cookie, csrf(),
                completePayload(seconds, key(), "TIMER", UUID.randomUUID().toString()));
        assertThat(result.getResponse().getStatus()).isEqualTo(200);
        assertThat(database.update("UPDATE plan_tasks SET completed_at = ? WHERE environment = 'local' AND id = ?",
                LocalDateTime.ofInstant(Instant.parse(instant), ZoneOffset.UTC), task)).isEqualTo(1);
        return task;
    }

    private long completionsOn(PlanDtos.OverviewResponse report, LocalDate day) {
        return report.completionActivity().days().stream().filter(cell -> cell.date().equals(day))
                .findFirst().orElseThrow().completedTasks();
    }

    @Test
    void completionReceiptProtectsOriginalInputsAndReportsAllThreeOutcomes() throws Exception {
        String cookie = signUp();
        String task = createTask(cookie, createGoal(cookie), "回执恢复");
        String requestKey = key();
        String segment = UUID.randomUUID().toString();
        Map<String, Object> original = completePayload(25, requestKey, "TIMER", segment);
        String mutation = "/plan/tasks/" + task + "/complete";
        String lookup = "/plan/tasks/" + task + "/completion-receipt";

        MvcResult unobserved = postPlan(lookup, cookie, null, original);
        assertThat(unobserved.getResponse().getHeader("Cache-Control")).contains("no-store");
        assertThat(body(unobserved).get("state").asText()).isEqualTo("UNKNOWN");
        assertThat(body(unobserved).get("task").isNull()).isTrue();
        assertThat(body(unobserved).get("retry_allowed").asBoolean()).isTrue();
        assertThat(postPlan(mutation, cookie, csrf(), original).getResponse().getStatus()).isEqualTo(200);
        MvcResult receipt = postPlan(lookup, cookie, null, original);
        assertThat(body(receipt).get("state").asText()).isEqualTo("COMMITTED");
        assertThat(body(receipt).at("/task/task_id").asText()).isEqualTo(task);
        assertThat(body(receipt).at("/task/spent_seconds").asInt()).isEqualTo(25);

        assertThat(postPlan(lookup, signUp(), null, original).getResponse().getStatus()).isEqualTo(404);
        assertThat(postPlan(lookup, cookie, null, completePayload(26, requestKey, "TIMER", segment))
                .getResponse().getStatus()).isEqualTo(409);
        assertThat(postPlan(mutation, cookie, csrf(), original).getResponse().getStatus()).isEqualTo(200);

        Map<String, Object> otherKey = completePayload(60, key(), "MANUAL", null);
        assertThat(postPlan(mutation, cookie, csrf(), otherKey).getResponse().getStatus()).isEqualTo(409);
        JsonNode rejected = body(postPlan(lookup, cookie, null, otherKey));
        assertThat(rejected.get("state").asText()).isEqualTo("REJECTED");
        assertThat(rejected.get("rejection_code").asText()).isEqualTo("TASK_ALREADY_DONE");
        assertThat(rejected.get("original_http_status").asInt()).isEqualTo(409);
        assertThat(rejected.get("task").isNull()).isTrue();
        assertThat(segmentCount(segment)).isEqualTo(1);

        database.update("UPDATE plan_receipts SET request_hash = NULL WHERE environment = 'local' AND request_key = ?",
                requestKey);
        JsonNode legacy = body(postPlan(lookup, cookie, null, original));
        assertThat(legacy.get("state").asText()).isEqualTo("UNKNOWN");
        assertThat(legacy.get("retry_allowed").asBoolean()).isFalse();
    }

    @Test
    void disconnectedTransactionLeavesUnknownIntentAndNoTaskOrSegmentEffect() throws Exception {
        String cookie = signUp();
        String task = createTask(cookie, createGoal(cookie), "提交前中断");
        String segment = UUID.randomUUID().toString();
        PlanDtos.CompleteRequest original = new PlanDtos.CompleteRequest(42, key(), segment, "TIMER");
        AtomicBoolean connectionAborted = new AtomicBoolean();
        JdbcTemplate instrumented = new JdbcTemplate(database.getDataSource()) {
            @Override
            public int update(String sql, Object... args) {
                int changed = super.update(sql, args);
                if (sql.stripLeading().startsWith("UPDATE plan_receipts SET operation_state")) {
                    TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
                        @Override
                        public void beforeCommit(boolean readOnly) {
                            try {
                                DataSourceUtils.getConnection(database.getDataSource()).abort(Runnable::run);
                                connectionAborted.set(true);
                            } catch (SQLException failed) {
                                throw new IllegalStateException(failed);
                            }
                        }
                    });
                }
                return changed;
            }
        };
        PlanService interrupted = new PlanService(instrumented, auth, transactions, "local");

        assertThatThrownBy(() -> interrupted.completeTask(cookie, task, original)).isInstanceOf(RuntimeException.class);
        assertThat(connectionAborted).isTrue();
        var unknown = plan.completionReceipt(cookie, task, original);
        assertThat(unknown.state()).isEqualTo("UNKNOWN");
        assertThat(unknown.retryAllowed()).isTrue();
        assertThat(segmentCount(segment)).isZero();
        assertThat(database.queryForObject("SELECT state FROM plan_tasks WHERE environment = 'local' AND id = ?",
                String.class, task)).isEqualTo("TODO");
        assertThat(plan.completeTask(cookie, task, original).spentSeconds()).isEqualTo(42);
        assertThat(plan.completionReceipt(cookie, task, original).state()).isEqualTo("COMMITTED");
        assertThat(segmentCount(segment)).isEqualTo(1);
    }

    private int segmentCount(String segment) {
        return database.queryForObject("SELECT COUNT(*) FROM plan_focus_segments WHERE environment = 'local' AND segment_id = ?",
                Integer.class, segment);
    }
}

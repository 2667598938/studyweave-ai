package com.studyweave.plan.web;

import com.studyweave.a1.A1Exception;
import com.studyweave.a1.AuthService;
import com.studyweave.plan.PlanDtos;
import com.studyweave.plan.PlanService;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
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

import java.time.LocalDate;
import java.util.List;

/**
 * PLAN-01 / PLAN-04 HTTP surface.
 *
 * Reads use the session cookie only. Writes additionally require the CSRF token
 * issued by /auth/bootstrap, exactly like the auth endpoints: the cookie is
 * SameSite=Lax, and the token is the defence in depth on top of it.
 */
@RestController
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
@RequestMapping("/plan")
public class PlanController {

    private static final String COOKIE = "sw_a1_session";

    private final PlanService plan;
    private final AuthService auth;

    public PlanController(PlanService plan, AuthService auth) {
        this.plan = plan;
        this.auth = auth;
    }

    @GetMapping("/overview")
    public PlanDtos.OverviewResponse overview(
            @CookieValue(name = COOKIE, required = false) String secret,
            @RequestParam(value = "timezone", required = false) String timezone) {
        return plan.overview(secret, timezone);
    }

    @PostMapping("/reporting-timezone")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void setReportingTimezone(
            @CookieValue(name = COOKIE, required = false) String secret,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody PlanDtos.ReportingTimezoneRequest request) {
        auth.requireCsrf(csrf);
        plan.setReportingTimezone(secret, request);
    }

    @GetMapping("/tasks")
    public List<PlanDtos.TaskResponse> tasks(
            @CookieValue(name = COOKIE, required = false) String secret,
            @org.springframework.web.bind.annotation.RequestParam("date") String date) {
        LocalDate day;
        try {
            day = LocalDate.parse(date);
        } catch (java.time.format.DateTimeParseException invalid) {
            throw new A1Exception("INVALID_REQUEST", "date must be ISO YYYY-MM-DD", 400);
        }
        return plan.tasksForDay(secret, day);
    }

    @PostMapping("/goals")
    @ResponseStatus(HttpStatus.CREATED)
    public PlanDtos.GoalResponse createGoal(
            @CookieValue(name = COOKIE, required = false) String secret,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @RequestBody PlanDtos.GoalRequest request) {
        auth.requireCsrf(csrf);
        return plan.createGoal(secret, request);
    }

    @PostMapping("/goals/{goalId}/tasks")
    @ResponseStatus(HttpStatus.CREATED)
    public PlanDtos.TaskResponse createTask(
            @CookieValue(name = COOKIE, required = false) String secret,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @PathVariable("goalId") String goalId,
            @RequestBody PlanDtos.TaskRequest request) {
        auth.requireCsrf(csrf);
        return plan.createTask(secret, goalId, request);
    }

    @PostMapping("/tasks/{taskId}/complete")
    public PlanDtos.TaskResponse completeTask(
            @CookieValue(name = COOKIE, required = false) String secret,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrf,
            @PathVariable("taskId") String taskId,
            @RequestBody PlanDtos.CompleteRequest request) {
        auth.requireCsrf(csrf);
        return plan.completeTask(secret, taskId, request);
    }

    @PostMapping("/tasks/{taskId}/completion-receipt")
    public ResponseEntity<PlanDtos.CompletionReceipt> completionReceipt(
            @CookieValue(name = COOKIE, required = false) String secret,
            @PathVariable("taskId") String taskId,
            @RequestBody PlanDtos.CompleteRequest request) {
        return ResponseEntity.ok()
                .cacheControl(CacheControl.noStore())
                .body(plan.completionReceipt(secret, taskId, request));
    }
}

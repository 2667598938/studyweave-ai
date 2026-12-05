package com.studyweave.plan;

import com.studyweave.a1.A1Exception;
import com.studyweave.a1.AuthService;
import com.studyweave.a1.Ulid;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;

import java.math.BigDecimal;
import java.sql.Date;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * PLAN-01 exam goal + PLAN-04 daily task candidate implementation.
 *
 * Product rules implemented here are the ones already approved:
 *  - a goal carries an exam and an explicit, caller-chosen exam year;
 *  - a daily task belongs to a goal, a subject and one calendar date;
 *  - completing a task records the actual focused seconds as evidence.
 *
 * Deliberately NOT implemented: automatic plan generation, spaced repetition,
 * diagnostics. Those rules are not frozen, so this service returns no invented
 * schedule and the UI offers only explicit task creation.
 *
 * Every statement is scoped by (environment, user_id); a task id from another
 * account resolves to "not found" and never leaks its existence.
 */
@Service
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
public class PlanService {

    private static final List<String> STATUSES = List.of("ACTIVE", "ARCHIVED");
    private static final int HEATMAP_DAYS = 28;
    private static final int MAX_STREAK_DAYS = 400;

    private record ReportingZone(ZoneId zone, boolean confirmed, Long version) {
    }

    private final JdbcTemplate jdbc;
    private final AuthService auth;
    private final String environment;
    private final TransactionTemplate receiptTransaction;

    public PlanService(JdbcTemplate jdbc,
                       AuthService auth,
                       PlatformTransactionManager transactions,
                       @Value("${studyweave.a1.environment:local}") String environment) {
        this.jdbc = jdbc;
        this.auth = auth;
        this.environment = environment;
        this.receiptTransaction = new TransactionTemplate(transactions);
        receiptTransaction.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
    }

    // ------------------------------------------------------------------ read

    public PlanDtos.OverviewResponse overview(String cookieSecret) {
        return overview(cookieSecret, null);
    }

    public PlanDtos.OverviewResponse overview(String cookieSecret, String timezone) {
        return overview(cookieSecret, timezone, Instant.now());
    }

    PlanDtos.OverviewResponse overview(String cookieSecret, String timezone, Instant asOf) {
        long userId = auth.requireUserId(cookieSecret);
        ReportingZone reporting = timezone == null || timezone.isBlank()
                ? reportingZone(userId) : new ReportingZone(parseReportingZone(timezone), true, null);
        LocalDate today = LocalDate.ofInstant(asOf, reporting.zone());

        List<PlanDtos.GoalResponse> goals = goals(userId, today);
        List<PlanDtos.TaskResponse> todayTasks = tasksForDay(userId, today);
        PlanDtos.Stats stats = stats(userId, today);
        List<PlanDtos.HeatmapCell> heatmap = heatmap(userId, today);

        long todaySeconds = todayTasks.stream().mapToLong(PlanDtos.TaskResponse::spentSeconds).sum();
        return new PlanDtos.OverviewResponse(
                goals,
                new PlanDtos.DaySummary(today, todayTasks,
                        todayTasks.stream().mapToInt(PlanDtos.TaskResponse::plannedMinutes).sum(),
                        (int) (todaySeconds / 60), todaySeconds),
                stats, heatmap, today, reporting.zone().getId(), reporting.confirmed(), reporting.version(),
                "PLAN_DUE_DATE", completionActivity(userId, today, reporting.zone(), asOf),
                new PlanDtos.StudyEvidenceDateSummary("OCCURRENCE_DATE_UNKNOWN", stats.totalSeconds()));
    }

    private ReportingZone reportingZone(long userId) {
        return jdbc.query("""
                SELECT timezone, version FROM plan_reporting_preferences
                WHERE environment = ? AND user_id = ?
                """, (row, number) -> new ReportingZone(ZoneId.of(row.getString("timezone")), true,
                row.getLong("version")), environment, userId).stream().findFirst()
                .orElseGet(() -> new ReportingZone(ZoneId.of("UTC"), false, null));
    }

    private static ZoneId parseReportingZone(String timezone) {
        String id = timezone == null ? "" : timezone.trim();
        require(id.equals("UTC") || (id.length() <= 64 && ZoneId.getAvailableZoneIds().contains(id)),
                "INVALID_TIMEZONE", "timezone must be a valid IANA zone such as Asia/Shanghai");
        return ZoneId.of(id);
    }

    public List<PlanDtos.TaskResponse> tasksForDay(String cookieSecret, LocalDate date) {
        long userId = auth.requireUserId(cookieSecret);
        require(date != null, "INVALID_REQUEST", "date is required");
        return tasksForDay(userId, date);
    }

    // ------------------------------------------------------------------ write

    @Transactional
    public void setReportingTimezone(String cookieSecret, PlanDtos.ReportingTimezoneRequest request) {
        long userId = auth.requireUserId(cookieSecret);
        require(request != null, "INVALID_REQUEST", "body is required");
        String zone = parseReportingZone(request.timezone()).getId();
        LocalDateTime now = toDb(Instant.now());
        jdbc.update("""
                INSERT INTO plan_reporting_preferences (environment, user_id, timezone, version, updated_at)
                VALUES (?,?,?,1,?)
                ON DUPLICATE KEY UPDATE
                  version = version + IF(timezone <> ?, 1, 0),
                  updated_at = IF(timezone <> ?, ?, updated_at), timezone = ?
                """, environment, userId, zone, now, zone, zone, now, zone);
    }

    @Transactional
    public PlanDtos.GoalResponse createGoal(String cookieSecret, PlanDtos.GoalRequest req) {
        long userId = auth.requireUserId(cookieSecret);
        require(req != null, "INVALID_REQUEST", "body is required");
        requireKey(req.requestKey());
        // Body-bound idempotency: a key reused with a different goal payload is
        // a conflict, never the old result (R8-10). The id is generated up front
        // so the claim row can carry the eventual result id.
        String goalHash = requestHash("goal.create",
                req.title(), req.examName(), req.examYear(), req.examDate(),
                req.targetScore(), req.weeklyHours());
        Replay replay = findReceipt(userId, "goal.create", req.requestKey());
        if (replay != null) {
            if (!replay.matches(goalHash, null)) {
                throw requestKeyReused();
            }
            return goal(userId, replay.resultId(), LocalDate.now(reportingZone(userId).zone()));
        }
        String goalId = Ulid.next();

        String title = text(req.title(), 1, 120, "title");
        String examName = text(req.examName(), 1, 120, "exam_name");
        require(req.examYear() != null && req.examYear() >= 2000 && req.examYear() <= 2100,
                "INVALID_REQUEST", "exam_year must be a year between 2000 and 2100");
        require(req.weeklyHours() != null && req.weeklyHours() >= 1 && req.weeklyHours() <= 168,
                "INVALID_REQUEST", "weekly_hours must be between 1 and 168");
        if (req.targetScore() != null) {
            require(req.targetScore().signum() >= 0
                            && req.targetScore().compareTo(new BigDecimal("1000")) <= 0,
                    "INVALID_REQUEST", "target_score must be between 0 and 1000");
        }
        if (req.examDate() != null) {
            require(req.examDate().getYear() == req.examYear(),
                    "INVALID_REQUEST", "exam_date must fall in exam_year");
        }

        Instant now = Instant.now();
        jdbc.update("""
                INSERT INTO plan_goals
                  (environment, id, user_id, title, exam_name, exam_year, exam_date,
                   target_score, weekly_hours, status, created_at, updated_at)
                VALUES (?,?,?,?,?,?,?,?,?, 'ACTIVE', ?, ?)
                """, environment, goalId, userId, title, examName, req.examYear(),
                req.examDate() == null ? null : Date.valueOf(req.examDate()),
                req.targetScore(), req.weeklyHours(), toDb(now), toDb(now));
        recordReceipt(userId, "goal.create", req.requestKey(), goalHash, null, goalId);
        return goal(userId, goalId, LocalDate.ofInstant(now, reportingZone(userId).zone()));
    }

    @Transactional
    public PlanDtos.TaskResponse createTask(String cookieSecret, String goalId, PlanDtos.TaskRequest req) {
        long userId = auth.requireUserId(cookieSecret);
        require(req != null, "INVALID_REQUEST", "body is required");
        requireKey(req.requestKey());
        String taskHash = requestHash("task.create", goalId,
                req.title(), req.subject(), req.dueDate(), req.plannedMinutes());
        Replay replay = findReceipt(userId, "task.create", req.requestKey());
        if (replay != null) {
            if (!replay.matches(taskHash, null)) {
                throw requestKeyReused();
            }
            return task(userId, replay.resultId());
        }
        String taskId = Ulid.next();

        require(Ulid.isValid(goalId), "INVALID_REQUEST", "goal id is invalid");
        String title = text(req.title(), 1, 200, "title");
        String subject = text(req.subject(), 1, 32, "subject");
        require(req.dueDate() != null, "INVALID_REQUEST", "due_date is required");
        require(req.plannedMinutes() != null && req.plannedMinutes() >= 5 && req.plannedMinutes() <= 480,
                "INVALID_REQUEST", "planned_minutes must be between 5 and 480");

        Integer owns = jdbc.queryForObject("""
                SELECT COUNT(*) FROM plan_goals
                WHERE environment = ? AND id = ? AND user_id = ?
                """, Integer.class, environment, goalId, userId);
        require(owns != null && owns == 1, "GOAL_NOT_FOUND", "goal does not exist", 404);

        Instant now = Instant.now();
        jdbc.update("""
                INSERT INTO plan_tasks
                  (environment, id, user_id, goal_id, subject, title, due_date,
                   planned_minutes, spent_seconds, state, created_at)
                VALUES (?,?,?,?,?,?,?,?,0,'TODO',?)
                """, environment, taskId, userId, goalId, subject, title,
                Date.valueOf(req.dueDate()), req.plannedMinutes(), toDb(now));
        recordReceipt(userId, "task.create", req.requestKey(), taskHash, taskId, taskId);
        return task(userId, taskId);
    }

    /**
     * Completing a task records evidence, not a boolean: the focused seconds the
     * user actually spent.
     *
     * C5-R8 (R8-01/R8-03/R8-10):
     *  - the request key is claimed atomically and bound to (taskId, seconds,
     *    segmentId); a same-key/different-body replay is a 409;
     *  - a TIMER segment is inserted once and bound to exactly one task;
     *    reusing it for another task is rejected with SEGMENT_ALREADY_CONSUMED;
     *  - the task's conditional UPDATE stays the final guard against two
     *    different keys completing the same task.
     */
    public PlanDtos.TaskResponse completeTask(String cookieSecret, String taskId,
                                              PlanDtos.CompleteRequest req) {
        long userId = auth.requireUserId(cookieSecret);
        CompletionAttempt attempt = completionAttempt(taskId, req);
        requireOwnedTask(userId, taskId);
        recordCompletionIntent(userId, attempt);

        CompletionResult result = receiptTransaction.execute(status -> {
            CompletionRow receipt = completionRow(userId, attempt.requestKey(), true);
            if (receipt == null) throw new IllegalStateException("completion intent disappeared");
            verifyCompletionBinding(receipt, attempt);
            if ("COMMITTED".equals(receipt.state())) {
                if (receipt.hash() == null && !taskId.equals(receipt.resourceId())) throw requestKeyReused();
                return new CompletionResult(task(userId, taskId), null);
            }
            if ("REJECTED".equals(receipt.state())) {
                throw new A1Exception(receipt.rejectionCode(), "task completion was rejected", receipt.httpStatus());
            }

            Object businessStart = status.createSavepoint();
            try {
                return new CompletionResult(applyCompletion(userId, attempt), null);
            } catch (A1Exception failure) {
                if (failure.httpStatus() < 400 || failure.httpStatus() >= 500
                        || "SEGMENT_BIND_FAILED".equals(failure.code())) throw failure;
                status.rollbackToSavepoint(businessStart);
                finishCompletion(userId, attempt, "REJECTED", failure.code(), failure.httpStatus());
                return new CompletionResult(null, failure);
            }
        });
        if (result.failure() != null) throw result.failure();
        return result.task();
    }

    public PlanDtos.CompletionReceipt completionReceipt(String cookieSecret, String taskId, PlanDtos.CompleteRequest req) {
        long userId = auth.requireUserId(cookieSecret);
        CompletionAttempt attempt = completionAttempt(taskId, req);
        requireOwnedTask(userId, taskId);
        CompletionRow row = completionRow(userId, attempt.requestKey(), false);
        if (row == null) return new PlanDtos.CompletionReceipt("UNKNOWN", null, null, null, true);
        verifyCompletionBinding(row, attempt);
        if (row.hash() == null) return new PlanDtos.CompletionReceipt("UNKNOWN", null, null, null, false);
        return switch (row.state()) {
            case "COMMITTED" -> new PlanDtos.CompletionReceipt("COMMITTED", task(userId, taskId), null, 200, false);
            case "REJECTED" -> new PlanDtos.CompletionReceipt("REJECTED", null, row.rejectionCode(), row.httpStatus(), false);
            default -> new PlanDtos.CompletionReceipt("UNKNOWN", null, null, null, true);
        };
    }

    private record CompletionAttempt(String taskId, String requestKey, int seconds, String source,
                                     String segmentId, String hash) {
    }

    private record CompletionRow(String command, String resultId, String resourceId, String hash,
                                 String state, String rejectionCode, Integer httpStatus) {
    }

    private record CompletionResult(PlanDtos.TaskResponse task, A1Exception failure) {
    }

    private static CompletionAttempt completionAttempt(String taskId, PlanDtos.CompleteRequest req) {
        require(req != null, "INVALID_REQUEST", "body is required");
        requireKey(req.requestKey());
        require(Ulid.isValid(taskId), "INVALID_REQUEST", "task id is invalid");
        int seconds = req.spentSeconds() == null ? 0 : req.spentSeconds();
        require(seconds >= 0 && seconds <= 86400,
                "INVALID_REQUEST", "spent_seconds must be between 0 and 86400");

        String source = req.source() == null
                ? (req.segmentId() == null ? "MANUAL" : "TIMER")
                : req.source().trim().toUpperCase(java.util.Locale.ROOT);
        require(source.equals("TIMER") || source.equals("MANUAL"),
                "INVALID_REQUEST", "source must be TIMER or MANUAL");
        String segmentId = req.segmentId();
        if ("TIMER".equals(source)) {
            require(segmentId != null && segmentId.matches("[0-9a-fA-F-]{8,36}"),
                    "INVALID_REQUEST", "segment_id is required for TIMER evidence");
            require(seconds > 0, "INVALID_REQUEST", "timer evidence must contain positive seconds");
        } else {
            require(segmentId == null || segmentId.isBlank(),
                    "INVALID_REQUEST", "MANUAL declarations must not carry a segment_id");
            segmentId = null;
        }

        return new CompletionAttempt(taskId, req.requestKey(), seconds, source, segmentId,
                requestHash("task.complete", taskId, seconds, source, segmentId == null ? "" : segmentId));
    }

    private PlanDtos.TaskResponse applyCompletion(long userId, CompletionAttempt attempt) {
        String taskId = attempt.taskId();

        // A receipt lock serializes one key. The task row also serializes
        // different keys that try to complete the same task.
        List<Map<String, Object>> locked = jdbc.queryForList("""
                SELECT state FROM plan_tasks
                 WHERE environment = ? AND id = ? AND user_id = ?
                 FOR UPDATE
                """, environment, taskId, userId);
        require(!locked.isEmpty(), "TASK_NOT_FOUND", "task does not exist", 404);

        String state = String.valueOf(locked.get(0).get("state"));
        require("TODO".equals(state), "TASK_ALREADY_DONE", "task was already completed", 409);

        if (attempt.segmentId() != null) {
            bindSegment(userId, attempt.segmentId(), attempt.source(), attempt.seconds(), taskId, attempt.requestKey());
        }

        int changed = jdbc.update("""
                UPDATE plan_tasks
                   SET state = 'DONE', spent_seconds = ?, completed_at = ?
                 WHERE environment = ? AND id = ? AND user_id = ? AND state = 'TODO'
                """, attempt.seconds(), toDb(Instant.now()), environment, taskId, userId);
        if (changed != 1) {
            throw new A1Exception("TASK_ALREADY_DONE", "task was already completed", 409);
        }
        finishCompletion(userId, attempt, "COMMITTED", null, null);
        return task(userId, taskId);
    }

    private void requireOwnedTask(long userId, String taskId) {
        Integer count = jdbc.queryForObject("""
                SELECT COUNT(*) FROM plan_tasks WHERE environment = ? AND user_id = ? AND id = ?
                """, Integer.class, environment, userId, taskId);
        require(count != null && count == 1, "TASK_NOT_FOUND", "task does not exist", 404);
    }

    private void recordCompletionIntent(long userId, CompletionAttempt attempt) {
        if (completionRow(userId, attempt.requestKey(), false) != null) return;
        try {
            receiptTransaction.executeWithoutResult(status -> jdbc.update("""
                    INSERT INTO plan_receipts (environment, user_id, request_key, command, request_hash,
                                               result_id, created_at, operation_state)
                    VALUES (?,?,?,'task.complete',?,?,?,'UNKNOWN')
                    """, environment, userId, attempt.requestKey(), attempt.hash(), attempt.taskId(), toDb(Instant.now())));
        } catch (DuplicateKeyException concurrentIntent) {
            // The executing transaction checks the winner's binding under the receipt lock.
        }
    }

    private CompletionRow completionRow(long userId, String requestKey, boolean lock) {
        String query = """
                SELECT command, result_id, resource_id, request_hash, operation_state, rejection_code, rejection_http_status
                FROM plan_receipts WHERE environment = ? AND user_id = ? AND request_key = ?
                """;
        if (lock) query += "FOR UPDATE";
        return jdbc.query(query, (row, number) -> new CompletionRow(row.getString("command"),
                row.getString("result_id"), row.getString("resource_id"), row.getString("request_hash"),
                row.getString("operation_state"), row.getString("rejection_code"),
                row.getObject("rejection_http_status", Integer.class)), environment, userId, requestKey)
                .stream().findFirst().orElse(null);
    }

    private static void verifyCompletionBinding(CompletionRow row, CompletionAttempt attempt) {
        if (!"task.complete".equals(row.command()) || !attempt.taskId().equals(row.resultId())
                || (row.hash() != null && !row.hash().equals(attempt.hash()))) throw requestKeyReused();
    }

    private void finishCompletion(long userId, CompletionAttempt attempt, String state, String code, Integer httpStatus) {
        String completedResource = "COMMITTED".equals(state) ? attempt.taskId() : null;
        int updated = jdbc.update("""
                UPDATE plan_receipts SET operation_state = ?, resource_id = ?, rejection_code = ?, rejection_http_status = ?
                WHERE environment = ? AND user_id = ? AND request_key = ? AND command = 'task.complete'
                  AND operation_state = 'UNKNOWN' AND request_hash = ?
                """, state, completedResource, code, httpStatus, environment, userId, attempt.requestKey(), attempt.hash());
        if (updated != 1) throw new IllegalStateException("completion receipt changed before settlement");
    }

    /**
     * Idempotent segment insert + single-task binding. The primary key
     * (environment, user_id, segment_id) makes a concurrent duplicate insert
     * fail; we then read the existing row and only accept it when it is the
     * SAME segment (same task, seconds and request) — otherwise the segment
     * has already been spent elsewhere.
     */
    private void bindSegment(long userId, String segmentId, String source, int seconds,
                             String taskId, String requestKey) {
        Instant now = Instant.now();
        try {
            jdbc.update("""
                    INSERT INTO plan_focus_segments
                      (environment, user_id, segment_id, source, mode, seconds,
                       task_id, request_key, created_at, consumed_at)
                    VALUES (?,?,?,?, 'TIMER', ?,?,?,?,?)
                    """, environment, userId, segmentId, source, seconds, taskId,
                    requestKey, toDb(now), toDb(now));
            return;
        } catch (org.springframework.dao.DuplicateKeyException race) {
            // Fall through to the authoritative row read.
        }
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT task_id, seconds FROM plan_focus_segments
                WHERE environment = ? AND user_id = ? AND segment_id = ?
                FOR UPDATE
                """, environment, userId, segmentId);
        if (rows.isEmpty()) {
            throw new A1Exception("SEGMENT_BIND_FAILED", "timer evidence could not be recorded", 409);
        }
        Map<String, Object> row = rows.get(0);
        String boundTask = row.get("task_id") == null ? null : String.valueOf(row.get("task_id"));
        int boundSeconds = ((Number) row.get("seconds")).intValue();
        if (!taskId.equals(boundTask) || boundSeconds != seconds) {
            throw new A1Exception("SEGMENT_ALREADY_CONSUMED",
                    "this focus segment was already used for another task", 409);
        }
    }

    // ------------------------------------------------------------------ internals

    private List<PlanDtos.GoalResponse> goals(long userId, LocalDate today) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT g.id, g.title, g.exam_name, g.exam_year, g.exam_date, g.target_score,
                       g.weekly_hours, g.status,
                       (SELECT COUNT(*) FROM plan_tasks t
                         WHERE t.environment = g.environment AND t.goal_id = g.id
                           AND t.user_id = g.user_id) AS task_count,
                       (SELECT COUNT(*) FROM plan_tasks t
                         WHERE t.environment = g.environment AND t.goal_id = g.id
                           AND t.user_id = g.user_id
                           AND t.state = 'DONE') AS done_count
                FROM plan_goals g
                WHERE g.environment = ? AND g.user_id = ? AND g.status <> 'ARCHIVED'
                ORDER BY g.created_at DESC
                """, environment, userId);
        List<PlanDtos.GoalResponse> out = new ArrayList<>();
        for (Map<String, Object> r : rows) {
            LocalDate examDate = r.get("exam_date") == null ? null
                    : ((java.sql.Date) r.get("exam_date")).toLocalDate();
            Long days = examDate == null ? null : (long) ChronoUnit.DAYS.between(today, examDate);
            out.add(new PlanDtos.GoalResponse(
                    String.valueOf(r.get("id")),
                    String.valueOf(r.get("title")),
                    String.valueOf(r.get("exam_name")),
                    ((Number) r.get("exam_year")).intValue(),
                    examDate,
                    (BigDecimal) r.get("target_score"),
                    ((Number) r.get("weekly_hours")).intValue(),
                    String.valueOf(r.get("status")),
                    days,
                    ((Number) r.get("task_count")).intValue(),
                    ((Number) r.get("done_count")).intValue()));
        }
        return out;
    }

    private PlanDtos.GoalResponse goal(long userId, String goalId, LocalDate today) {
        List<PlanDtos.GoalResponse> all = goals(userId, today);
        return all.stream().filter(g -> g.goalId().equals(goalId)).findFirst()
                .orElseThrow(() -> new A1Exception("GOAL_NOT_FOUND", "goal does not exist", 404));
    }

    private List<PlanDtos.TaskResponse> tasksForDay(long userId, LocalDate date) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT id, goal_id, title, subject, due_date, planned_minutes,
                       spent_seconds, state, completed_at
                FROM plan_tasks
                WHERE environment = ? AND user_id = ? AND due_date = ?
                ORDER BY state DESC, created_at
                """, environment, userId, Date.valueOf(date));
        List<PlanDtos.TaskResponse> out = new ArrayList<>();
        for (Map<String, Object> r : rows) {
            out.add(new PlanDtos.TaskResponse(
                    String.valueOf(r.get("id")),
                    String.valueOf(r.get("goal_id")),
                    String.valueOf(r.get("title")),
                    String.valueOf(r.get("subject")),
                    ((java.sql.Date) r.get("due_date")).toLocalDate(),
                    ((Number) r.get("planned_minutes")).intValue(),
                    ((Number) r.get("spent_seconds")).intValue(),
                    String.valueOf(r.get("state")),
                    r.get("completed_at") == null ? null : toInstant(r.get("completed_at"))));
        }
        return out;
    }

    private PlanDtos.TaskResponse task(long userId, String taskId) {
        List<PlanDtos.TaskResponse> rows = jdbc.query("""
                SELECT id, goal_id, title, subject, due_date, planned_minutes,
                       spent_seconds, state, completed_at
                FROM plan_tasks WHERE environment = ? AND id = ? AND user_id = ?
                """, (rs, i) -> new PlanDtos.TaskResponse(
                rs.getString("id"),
                rs.getString("goal_id"),
                rs.getString("title"),
                rs.getString("subject"),
                rs.getDate("due_date").toLocalDate(),
                rs.getInt("planned_minutes"),
                rs.getInt("spent_seconds"),
                rs.getString("state"),
                rs.getTimestamp("completed_at") == null ? null
                        : rs.getTimestamp("completed_at").toLocalDateTime().toInstant(ZoneOffset.UTC)),
                environment, taskId, userId);
        if (rows.isEmpty()) {
            throw new A1Exception("TASK_NOT_FOUND", "task does not exist", 404);
        }
        return rows.get(0);
    }

    private PlanDtos.Stats stats(long userId, LocalDate today) {
        Map<String, Object> totals = jdbc.queryForMap("""
                SELECT COUNT(*) AS total,
                       COALESCE(SUM(state = 'DONE'), 0) AS done,
                       COALESCE(SUM(spent_seconds), 0) AS seconds
                FROM plan_tasks WHERE environment = ? AND user_id = ?
                """, environment, userId);
        Integer activeGoals = jdbc.queryForObject("""
                SELECT COUNT(*) FROM plan_goals
                WHERE environment = ? AND user_id = ? AND status = 'ACTIVE'
                """, Integer.class, environment, userId);

        // Legacy streak by plan attribution date. Actual completion activity is separate.
        List<java.sql.Date> days = jdbc.queryForList("""
                SELECT DISTINCT due_date FROM plan_tasks
                WHERE environment = ? AND user_id = ? AND state = 'DONE'
                  AND due_date <= ?
                ORDER BY due_date DESC
                LIMIT ?
                """, java.sql.Date.class, environment, userId, Date.valueOf(today), MAX_STREAK_DAYS);
        int streak = 0;
        LocalDate cursor = today;
        for (java.sql.Date day : days) {
            LocalDate d = day.toLocalDate();
            if (d.equals(cursor)) {
                streak++;
                cursor = cursor.minusDays(1);
            } else if (d.isBefore(cursor)) {
                break;
            }
        }
        long totalSeconds = ((Number) totals.get("seconds")).longValue();
        return new PlanDtos.Stats(
                ((Number) totals.get("total")).longValue(),
                ((Number) totals.get("done")).longValue(),
                streak,
                totalSeconds / 60,
                activeGoals == null ? 0 : activeGoals,
                totalSeconds);
    }

    /** Calendar projection of task completion timestamps, independent of scheduled dates and durations. */
    private PlanDtos.CompletionActivity completionActivity(long userId, LocalDate today, ZoneId zone, Instant asOf) {
        LocalDate firstStreakDay = today.minusDays(MAX_STREAK_DAYS);
        Map<LocalDate, Long> counts = new LinkedHashMap<>();
        jdbc.query("""
                SELECT completed_at FROM plan_tasks
                WHERE environment = ? AND user_id = ? AND state = 'DONE'
                  AND completed_at >= ? AND completed_at <= ?
                """, row -> {
            Instant completedAt = row.getObject("completed_at", LocalDateTime.class).toInstant(ZoneOffset.UTC);
            counts.merge(LocalDate.ofInstant(completedAt, zone), 1L, Long::sum);
        }, environment, userId, toDb(firstStreakDay.atStartOfDay(zone).toInstant()), toDb(asOf));

        int streakDays = 0;
        for (LocalDate day = today; counts.containsKey(day); day = day.minusDays(1)) {
            streakDays++;
        }
        List<PlanDtos.TaskCompletionDay> days = new ArrayList<>();
        for (LocalDate day = today.minusDays(HEATMAP_DAYS - 1); !day.isAfter(today); day = day.plusDays(1)) {
            days.add(new PlanDtos.TaskCompletionDay(day, counts.getOrDefault(day, 0L)));
        }
        return new PlanDtos.CompletionActivity("TASK_COMPLETED_AT", counts.getOrDefault(today, 0L),
                Math.min(streakDays, MAX_STREAK_DAYS), streakDays > MAX_STREAK_DAYS, List.copyOf(days));
    }

    /** Completed tasks and focused minutes per day, oldest first. */
    private List<PlanDtos.HeatmapCell> heatmap(long userId, LocalDate today) {
        LocalDate from = today.minusDays(HEATMAP_DAYS - 1);
        Map<LocalDate, long[]> byDay = new LinkedHashMap<>();
        for (LocalDate d = from; !d.isAfter(today); d = d.plusDays(1)) {
            byDay.put(d, new long[2]);
        }
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT due_date, COUNT(*) AS done, COALESCE(SUM(spent_seconds), 0) AS seconds
                FROM plan_tasks
                WHERE environment = ? AND user_id = ? AND state = 'DONE' AND due_date >= ?
                GROUP BY due_date
                """, environment, userId, Date.valueOf(from));
        for (Map<String, Object> r : rows) {
            LocalDate d = ((java.sql.Date) r.get("due_date")).toLocalDate();
            long[] cell = byDay.get(d);
            if (cell != null) {
                cell[0] = ((Number) r.get("done")).longValue();
                cell[1] = ((Number) r.get("seconds")).longValue();
            }
        }
        List<PlanDtos.HeatmapCell> out = new ArrayList<>();
        byDay.forEach((date, cell) -> out.add(
                new PlanDtos.HeatmapCell(date, (int) cell[0], (int) (cell[1] / 60), cell[1])));
        return out;
    }

    /** Find the receipt from a previous goal or task creation. */
    private Replay findReceipt(long userId, String command, String requestKey) {
        List<Replay> rows = jdbc.query("""
                SELECT result_id, request_hash, resource_id
                  FROM plan_receipts
                 WHERE environment = ? AND user_id = ? AND request_key = ? AND command = ?
                """, (rs, i) -> new Replay(
                rs.getString("result_id"),
                rs.getString("request_hash"),
                rs.getString("resource_id")),
                environment, userId, requestKey, command);
        return rows.isEmpty() ? null : rows.get(0);
    }

    /** Insert the success receipt in the SAME transaction as the business effect. */
    private void recordReceipt(long userId, String command, String requestKey,
                               String requestHash, String resourceId, String resultId) {
        try {
            jdbc.update("""
                    INSERT INTO plan_receipts
                      (environment, user_id, request_key, command, request_hash,
                       resource_id, result_id, created_at)
                    VALUES (?,?,?,?,?,?,?,?)
                    """, environment, userId, requestKey, command, requestHash,
                    resourceId, resultId, toDb(Instant.now()));
        } catch (org.springframework.dao.DuplicateKeyException duplicate) {
            // Same request key replayed concurrently (create commands have no
            // row lock). The transaction rolls back; the client retries the
            // same stable key and then reads the winner's committed receipt.
            throw new A1Exception("REQUEST_IN_PROGRESS",
                    "the same request is being processed; retry with the same request_key", 409);
        }
    }

    private record Replay(String resultId, String requestHash, String resourceId) {
        boolean matches(String expectedHash, String expectedResource) {
            // Legacy rows (pre-V16) have a NULL hash: they predate body binding,
            // so only the resource can be checked. create-goal receipts have no
            // resource and remain replayable by their original key.
            if (requestHash == null) {
                return expectedResource == null || expectedResource.equals(resourceId);
            }
            return requestHash.equals(expectedHash)
                    && (expectedResource == null || expectedResource.equals(resourceId));
        }
    }

    private static A1Exception requestKeyReused() {
        return new A1Exception("REQUEST_KEY_REUSED",
                "request_key was already used with a different request", 409);
    }

    /**
     * Stable SHA-256 fingerprint of command, path resource and normalized
     * scalar arguments. Values are appended in a fixed order with a length
     * prefix, so concatenation ambiguity cannot make two different payloads
     * hash identically. No JSON mapper or locale-dependent formatting.
     */
    private static String requestHash(String command, String resource, Object... values) {
        StringBuilder canonical = new StringBuilder(command).append('|')
                .append(resource == null ? "" : resource);
        for (Object value : values) {
            String rendered = renderHashValue(value);
            canonical.append('|').append(rendered.length()).append(':').append(rendered);
        }
        try {
            return sha256Hex(canonical.toString());
        } catch (Exception e) {
            throw new IllegalStateException("cannot hash request", e);
        }
    }

    private static String renderHashValue(Object value) {
        if (value == null) return "<null>";
        if (value instanceof java.time.LocalDate date) return date.toString();
        if (value instanceof BigDecimal decimal) return decimal.stripTrailingZeros().toPlainString();
        return String.valueOf(value);
    }

    private static String sha256Hex(String input) throws Exception {
        byte[] digest = java.security.MessageDigest.getInstance("SHA-256")
                .digest(input.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        return java.util.HexFormat.of().formatHex(digest);
    }

    private static void requireKey(String requestKey) {
        require(requestKey != null && requestKey.length() >= 16 && requestKey.length() <= 128,
                "INVALID_REQUEST", "request_key must be 16..128 chars");
    }

    private static String text(String value, int min, int max, String field) {
        require(value != null, "INVALID_REQUEST", field + " is required");
        String trimmed = value.trim();
        require(trimmed.length() >= min && trimmed.length() <= max,
                "INVALID_REQUEST", field + " must be " + min + ".." + max + " chars");
        return trimmed;
    }

    private static LocalDateTime toDb(Instant instant) {
        return LocalDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(Object value) {
        if (value instanceof LocalDateTime ldt) {
            return ldt.toInstant(ZoneOffset.UTC);
        }
        if (value instanceof java.sql.Timestamp ts) {
            return ts.toLocalDateTime().toInstant(ZoneOffset.UTC);
        }
        throw new IllegalStateException("unexpected temporal value: " + value);
    }

    private static void require(boolean condition, String code, String message) {
        require(condition, code, message, 400);
    }

    private static void require(boolean condition, String code, String message, int status) {
        if (!condition) {
            throw new A1Exception(code, message, status);
        }
    }
}

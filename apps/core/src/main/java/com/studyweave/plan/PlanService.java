package com.studyweave.plan;

import com.studyweave.a1.A1Exception;
import com.studyweave.a1.AuthService;
import com.studyweave.a1.Ulid;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.sql.Date;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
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

    private final JdbcTemplate jdbc;
    private final AuthService auth;
    private final String environment;

    public PlanService(JdbcTemplate jdbc,
                       AuthService auth,
                       @Value("${studyweave.a1.environment:local}") String environment) {
        this.jdbc = jdbc;
        this.auth = auth;
        this.environment = environment;
    }

    // ------------------------------------------------------------------ read

    public PlanDtos.OverviewResponse overview(String cookieSecret) {
        long userId = auth.requireUserId(cookieSecret);
        LocalDate today = LocalDate.now(ZoneOffset.UTC);

        List<PlanDtos.GoalResponse> goals = goals(userId, today);
        List<PlanDtos.TaskResponse> todayTasks = tasksForDay(userId, today);
        PlanDtos.Stats stats = stats(userId, today);
        List<PlanDtos.HeatmapCell> heatmap = heatmap(userId, today);

        return new PlanDtos.OverviewResponse(
                goals,
                new PlanDtos.DaySummary(today, todayTasks,
                        todayTasks.stream().mapToInt(PlanDtos.TaskResponse::plannedMinutes).sum(),
                        todayTasks.stream().mapToInt(t -> t.spentSeconds() / 60).sum()),
                stats, heatmap, today);
    }

    public List<PlanDtos.TaskResponse> tasksForDay(String cookieSecret, LocalDate date) {
        long userId = auth.requireUserId(cookieSecret);
        require(date != null, "INVALID_REQUEST", "date is required");
        return tasksForDay(userId, date);
    }

    // ------------------------------------------------------------------ write

    @Transactional
    public PlanDtos.GoalResponse createGoal(String cookieSecret, PlanDtos.GoalRequest req) {
        long userId = auth.requireUserId(cookieSecret);
        require(req != null, "INVALID_REQUEST", "body is required");
        requireKey(req.requestKey());
        Optional<String> replay = replayId(userId, "goal.create", req.requestKey());
        if (replay.isPresent()) {
            return goal(userId, replay.get(), LocalDate.now(ZoneOffset.UTC));
        }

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
        String goalId = Ulid.next();
        jdbc.update("""
                INSERT INTO plan_goals
                  (environment, id, user_id, title, exam_name, exam_year, exam_date,
                   target_score, weekly_hours, status, created_at, updated_at)
                VALUES (?,?,?,?,?,?,?,?,?, 'ACTIVE', ?, ?)
                """, environment, goalId, userId, title, examName, req.examYear(),
                req.examDate() == null ? null : Date.valueOf(req.examDate()),
                req.targetScore(), req.weeklyHours(), toDb(now), toDb(now));
        recordReceipt(userId, "goal.create", req.requestKey(), goalId);
        return goal(userId, goalId, LocalDate.now(ZoneOffset.UTC));
    }

    @Transactional
    public PlanDtos.TaskResponse createTask(String cookieSecret, String goalId, PlanDtos.TaskRequest req) {
        long userId = auth.requireUserId(cookieSecret);
        require(req != null, "INVALID_REQUEST", "body is required");
        requireKey(req.requestKey());
        Optional<String> replay = replayId(userId, "task.create", req.requestKey());
        if (replay.isPresent()) {
            return task(userId, replay.get());
        }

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
        String taskId = Ulid.next();
        jdbc.update("""
                INSERT INTO plan_tasks
                  (environment, id, user_id, goal_id, subject, title, due_date,
                   planned_minutes, spent_seconds, state, created_at)
                VALUES (?,?,?,?,?,?,?,?,0,'TODO',?)
                """, environment, taskId, userId, goalId, subject, title,
                Date.valueOf(req.dueDate()), req.plannedMinutes(), toDb(now));
        recordReceipt(userId, "task.create", req.requestKey(), taskId);
        return task(userId, taskId);
    }

    /**
     * Completing a task records evidence, not a boolean: the focused seconds the
     * user actually spent. A second completion of the same task is refused
     * instead of silently overwriting the recorded time.
     */
    @Transactional
    public PlanDtos.TaskResponse completeTask(String cookieSecret, String taskId,
                                              PlanDtos.CompleteRequest req) {
        long userId = auth.requireUserId(cookieSecret);
        require(req != null, "INVALID_REQUEST", "body is required");
        requireKey(req.requestKey());
        require(Ulid.isValid(taskId), "INVALID_REQUEST", "task id is invalid");
        require(req.spentSeconds() == null
                        || (req.spentSeconds() >= 0 && req.spentSeconds() <= 86400),
                "INVALID_REQUEST", "spent_seconds must be between 0 and 86400");

        Optional<String> replay = replayId(userId, "task.complete", req.requestKey());
        if (replay.isPresent()) {
            return task(userId, replay.get());
        }

        int changed = jdbc.update("""
                UPDATE plan_tasks
                   SET state = 'DONE', spent_seconds = ?, completed_at = ?
                 WHERE environment = ? AND id = ? AND user_id = ? AND state = 'TODO'
                """, req.spentSeconds() == null ? 0 : req.spentSeconds(),
                toDb(Instant.now()), environment, taskId, userId);
        if (changed != 1) {
            Integer exists = jdbc.queryForObject("""
                    SELECT COUNT(*) FROM plan_tasks
                    WHERE environment = ? AND id = ? AND user_id = ?
                    """, Integer.class, environment, taskId, userId);
            require(exists != null && exists == 1, "TASK_NOT_FOUND", "task does not exist", 404);
            throw new A1Exception("TASK_ALREADY_DONE", "task was already completed", 409);
        }
        recordReceipt(userId, "task.complete", req.requestKey(), taskId);
        return task(userId, taskId);
    }

    // ------------------------------------------------------------------ internals

    private List<PlanDtos.GoalResponse> goals(long userId, LocalDate today) {
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT g.id, g.title, g.exam_name, g.exam_year, g.exam_date, g.target_score,
                       g.weekly_hours, g.status,
                       (SELECT COUNT(*) FROM plan_tasks t
                         WHERE t.environment = g.environment AND t.goal_id = g.id) AS task_count,
                       (SELECT COUNT(*) FROM plan_tasks t
                         WHERE t.environment = g.environment AND t.goal_id = g.id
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

        // Streak: consecutive days, ending today, with at least one completed task.
        List<java.sql.Date> days = jdbc.queryForList("""
                SELECT DISTINCT due_date FROM plan_tasks
                WHERE environment = ? AND user_id = ? AND state = 'DONE'
                  AND due_date <= ?
                ORDER BY due_date DESC
                LIMIT 400
                """, java.sql.Date.class, environment, userId, Date.valueOf(today));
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
        return new PlanDtos.Stats(
                ((Number) totals.get("total")).longValue(),
                ((Number) totals.get("done")).longValue(),
                streak,
                ((Number) totals.get("seconds")).longValue() / 60,
                activeGoals == null ? 0 : activeGoals);
    }

    /** Completed tasks and focused minutes per day, oldest first. */
    private List<PlanDtos.HeatmapCell> heatmap(long userId, LocalDate today) {
        LocalDate from = today.minusDays(HEATMAP_DAYS - 1);
        Map<LocalDate, int[]> byDay = new LinkedHashMap<>();
        for (LocalDate d = from; !d.isAfter(today); d = d.plusDays(1)) {
            byDay.put(d, new int[2]);
        }
        List<Map<String, Object>> rows = jdbc.queryForList("""
                SELECT due_date, COUNT(*) AS done, COALESCE(SUM(spent_seconds), 0) AS seconds
                FROM plan_tasks
                WHERE environment = ? AND user_id = ? AND state = 'DONE' AND due_date >= ?
                GROUP BY due_date
                """, environment, userId, Date.valueOf(from));
        for (Map<String, Object> r : rows) {
            LocalDate d = ((java.sql.Date) r.get("due_date")).toLocalDate();
            int[] cell = byDay.get(d);
            if (cell != null) {
                cell[0] = ((Number) r.get("done")).intValue();
                cell[1] = (int) (((Number) r.get("seconds")).longValue() / 60);
            }
        }
        List<PlanDtos.HeatmapCell> out = new ArrayList<>();
        byDay.forEach((date, cell) -> out.add(
                new PlanDtos.HeatmapCell(date, cell[0], cell[1])));
        return out;
    }

    private Optional<String> replayId(long userId, String command, String requestKey) {
        return jdbc.queryForList("""
                SELECT result_id FROM plan_receipts
                WHERE environment = ? AND user_id = ? AND request_key = ? AND command = ?
                """, String.class, environment, userId, requestKey, command).stream().findFirst();
    }

    private void recordReceipt(long userId, String command, String requestKey, String resultId) {
        jdbc.update("""
                INSERT IGNORE INTO plan_receipts
                  (environment, user_id, request_key, command, result_id, created_at)
                VALUES (?,?,?,?,?,?)
                """, environment, userId, requestKey, command, resultId, toDb(Instant.now()));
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

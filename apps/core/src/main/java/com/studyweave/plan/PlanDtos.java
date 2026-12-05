package com.studyweave.plan;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

/** Wire payloads for the PLAN-01 / PLAN-04 candidate endpoints (snake_case JSON). */
public final class PlanDtos {

    private PlanDtos() {
    }

    public record GoalRequest(
            String title,
            String examName,
            Integer examYear,
            LocalDate examDate,
            BigDecimal targetScore,
            Integer weeklyHours,
            String requestKey) {
    }

    public record GoalResponse(
            String goalId,
            String title,
            String examName,
            int examYear,
            LocalDate examDate,
            BigDecimal targetScore,
            int weeklyHours,
            String status,
            Long daysToExam,
            int taskCount,
            int completedTaskCount) {
    }

    public record TaskRequest(
            String title,
            String subject,
            LocalDate dueDate,
            Integer plannedMinutes,
            String requestKey) {
    }

    public record TaskResponse(
            String taskId,
            String goalId,
            String title,
            String subject,
            LocalDate dueDate,
            int plannedMinutes,
            int spentSeconds,
            String state,
            Instant completedAt) {
    }

    /**
     * Completion request.
     *
     * source = TIMER carries the client segment id; the server binds that
     * segment to at most one task (R8-01). source = MANUAL is an explicit
     * minute declaration and must not carry a segment id. A null source is
     * accepted for older clients and inferred from segmentId.
     */
    public record CompleteRequest(
            Integer spentSeconds,
            String requestKey,
            String segmentId,
            String source) {
    }

    public record CompletionReceipt(String state, TaskResponse task, String rejectionCode,
                                    Integer originalHttpStatus, boolean retryAllowed) {
    }

    public record DaySummary(
            LocalDate date,
            List<TaskResponse> tasks,
            int plannedMinutes,
            int completedMinutes,
            long completedSeconds) {
    }

    public record Stats(
            long totalTasks,
            long completedTasks,
            int streakDays,
            long totalMinutes,
            int activeGoals,
            long totalSeconds) {
    }

    public record HeatmapCell(LocalDate date, int completedTasks, int minutes, long seconds) {
    }

    public record ReportingTimezoneRequest(String timezone) {
    }

    public record TaskCompletionDay(LocalDate date, long completedTasks) {
    }

    public record CompletionActivity(String dateBasis, long completedToday, int streakDays, boolean streakTruncated,
                                     List<TaskCompletionDay> days) {
    }

    public record StudyEvidenceDateSummary(String dateBasis, long undatedReportedSeconds) {
    }

    public record OverviewResponse(
            List<GoalResponse> goals,
            DaySummary today,
            Stats stats,
            List<HeatmapCell> heatmap,
            LocalDate serverDate,
            String timezone,
            boolean timezoneConfirmed,
            Long timezoneVersion,
            /**
             * The legacy task slots, heatmap and streak use the attributed plan
             * day. Completion activity and evidence each carry their own basis.
             */
            String dateBasis,
            CompletionActivity completionActivity,
            StudyEvidenceDateSummary studyEvidenceDates) {
    }
}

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

    public record CompleteRequest(Integer spentSeconds, String requestKey) {
    }

    public record DaySummary(
            LocalDate date,
            List<TaskResponse> tasks,
            int plannedMinutes,
            int completedMinutes) {
    }

    public record Stats(
            long totalTasks,
            long completedTasks,
            int streakDays,
            long totalMinutes,
            int activeGoals) {
    }

    public record HeatmapCell(LocalDate date, int completedTasks, int minutes) {
    }

    public record OverviewResponse(
            List<GoalResponse> goals,
            DaySummary today,
            Stats stats,
            List<HeatmapCell> heatmap,
            LocalDate serverDate) {
    }
}

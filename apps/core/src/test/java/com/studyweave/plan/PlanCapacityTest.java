package com.studyweave.plan;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * PLAN-03 deterministic capacity arithmetic against the approved rules
 * (PLAN-03-R1 §3/§5): P03-08 overlap/occupancy, P03-09 budget-only,
 * P03-10 zero vs unknown, P03-12 midnight split, P03-14 daily/weekly caps.
 *
 * These are pure logic tests; no schedule is generated and no optimality is
 * claimed. DST, calendar exceptions and task ordering remain separate slices.
 */
class PlanCapacityTest {

    private static final LocalDate D = LocalDate.of(2026, 12, 7);

    @Test
    void overlappingAvailabilityCountsOnceAndOccupancyIsSubtractedOnce() {
        // P03-08 style: two overlapping windows 09:00-12:00 and 10:00-13:00,
        // fixed class 10:00-11:30 => union 240 gross, 90 occupied, 150 net.
        PlanCapacity.DayFacts facts = new PlanCapacity.DayFacts(
                D,
                PlanCapacity.intervals(9 * 60, 12 * 60, 10 * 60, 13 * 60),
                PlanCapacity.intervals(10 * 60, 11 * 60 + 30),
                null, null);

        PlanCapacity.DayCapacity day = PlanCapacity.day(facts);
        assertThat(day.grossAvailableMinutes()).isEqualTo(240);
        assertThat(day.occupiedMinutes()).isEqualTo(90);
        assertThat(day.netMinutes()).isEqualTo(150);
        assertThat(day.concreteWindows()).isTrue();
        assertThat(day.unknown()).isFalse();
    }

    @Test
    void budgetOnlyDayHasMinutesButNoConcreteWindows() {
        // P03-09: daily 120 budget with no intervals => 120 minutes, explicitly
        // NOT concrete start/end.
        PlanCapacity.DayCapacity day = PlanCapacity.day(new PlanCapacity.DayFacts(
                D, List.of(), List.of(), null, 120));
        assertThat(day.netMinutes()).isEqualTo(120);
        assertThat(day.concreteWindows()).isFalse();
        assertThat(day.unknown()).isFalse();
    }

    @Test
    void zeroAndUnknownAreDifferent() {
        // P03-10: explicit 0 is known-zero; missing budget is UNKNOWN, not 0
        // availability disguised as a fact.
        PlanCapacity.DayCapacity zero = PlanCapacity.day(new PlanCapacity.DayFacts(
                D, List.of(), List.of(), null, 0));
        PlanCapacity.DayCapacity unknown = PlanCapacity.day(new PlanCapacity.DayFacts(
                D, List.of(), List.of(), null, null));

        assertThat(zero.netMinutes()).isZero();
        assertThat(zero.unknown()).isFalse();
        assertThat(unknown.netMinutes()).isZero();
        assertThat(unknown.unknown()).isTrue();
    }

    @Test
    void crossingMidnightContributesOnlyPreMidnightHalfPerDate() {
        // P03-12: 23:30-00:30 is 30 minutes on each date. This day gets 30;
        // the next day supplies [00:00,00:30] as its own exception.
        PlanCapacity.DayFacts first = new PlanCapacity.DayFacts(
                D, PlanCapacity.intervals(23 * 60 + 30, 30), List.of(), null, null);
        PlanCapacity.DayFacts second = new PlanCapacity.DayFacts(
                D.plusDays(1), PlanCapacity.intervals(0, 30), List.of(), null, null);

        assertThat(PlanCapacity.day(first).netMinutes()).isEqualTo(30);
        assertThat(PlanCapacity.day(second).netMinutes()).isEqualTo(30);
    }

    @Test
    void dailyAndWeeklyLimitsAreHardAndNeverRelaxed() {
        // P03-14: 3h/day but weekly cap 10h; three days => 540 raw, capped 600?
        // Use four days: 720 raw > 600 weekly => 600.
        List<PlanCapacity.DayFacts> days = List.of(
                day(300, 180), day(300, 180), day(300, 180), day(300, 180));
        PlanCapacity.WeekCapacity week = PlanCapacity.week(days, 600, 700);

        assertThat(week.netMinutes()).isEqualTo(600);
        assertThat(week.unscheduledMinutes()).isEqualTo(100);
        assertThat(week.conflicts()).anyMatch(c -> c.startsWith("WEEKLY_LIMIT_CLAMPED"));
        assertThat(week.conflicts()).anyMatch(c -> c.startsWith("INSUFFICIENT_CAPACITY"));
        // Each day's own 3h cap was applied before the weekly cap.
        assertThat(week.days()).allMatch(d -> d.netMinutes() <= 180);
    }

    @Test
    void dailyLimitClampsAndReportsConflict() {
        PlanCapacity.DayCapacity day = PlanCapacity.day(day(300, 120));
        assertThat(day.netMinutes()).isEqualTo(120);
        assertThat(day.conflicts()).anyMatch(c -> c.startsWith("DAILY_LIMIT_CLAMPED"));
    }

    @Test
    void negativeLimitsAndBudgetsAreRejected() {
        assertThatThrownBy(() -> PlanCapacity.day(new PlanCapacity.DayFacts(
                D, List.of(), List.of(), -1, null)))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> PlanCapacity.week(List.of(), null, 0))
                .isInstanceOf(IllegalArgumentException.class);
    }

    private static PlanCapacity.DayFacts day(int availableMinutes, Integer dailyLimit) {
        // 09:00 through 09:00+availableMinutes (same day; tests stay < 24h).
        int start = 9 * 60;
        return new PlanCapacity.DayFacts(D,
                PlanCapacity.intervals(start, start + availableMinutes),
                List.of(), dailyLimit, null);
    }
}

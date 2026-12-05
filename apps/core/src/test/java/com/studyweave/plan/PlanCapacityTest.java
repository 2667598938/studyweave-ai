package com.studyweave.plan;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.util.List;
import java.util.stream.IntStream;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * PLAN-03 capacity arithmetic + C5-R9 hardening:
 * duplicate dates, overflow/physical bounds, unknown-day aggregation and
 * automatic midnight splitting of availability AND occupancy.
 */
class PlanCapacityTest {

    private static final LocalDate D = LocalDate.of(2026, 12, 7);

    @Test
    void overlappingAvailabilityCountsOnceAndOccupancyIsSubtractedOnce() {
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
        PlanCapacity.DayCapacity day = PlanCapacity.day(new PlanCapacity.DayFacts(
                D, List.of(), List.of(), null, 120));
        assertThat(day.netMinutes()).isEqualTo(120);
        assertThat(day.concreteWindows()).isFalse();
        assertThat(day.unknown()).isFalse();
    }

    @Test
    void zeroAndUnknownAreDifferent() {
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
    void crossingMidnightSplitsAvailabilityAndOccupancyAcrossDays() {
        // D availability 23:30-00:30; occupancy 23:45-00:15.
        // D: 30 available, 15 occupied => 15 net.
        // D+1: 30 available, 15 occupied => 15 net.
        PlanCapacity.DayFacts first = new PlanCapacity.DayFacts(
                D,
                PlanCapacity.intervals(23 * 60 + 30, 30),
                PlanCapacity.intervals(23 * 60 + 45, 15),
                null, null);
        PlanCapacity.DayFacts second = new PlanCapacity.DayFacts(
                D.plusDays(1), List.of(), List.of(), null, null);

        PlanCapacity.WeekCapacity week = PlanCapacity.week(
                List.of(first, second), null, 0);
        assertThat(week.days().get(0).grossAvailableMinutes()).isEqualTo(30);
        assertThat(week.days().get(0).occupiedMinutes()).isEqualTo(15);
        assertThat(week.days().get(0).netMinutes()).isEqualTo(15);
        assertThat(week.days().get(1).grossAvailableMinutes()).isEqualTo(30);
        assertThat(week.days().get(1).occupiedMinutes()).isEqualTo(15);
        assertThat(week.days().get(1).netMinutes()).isEqualTo(15);
    }

    @Test
    void windowsEndingAtMidnightDoNotNeedAnotherDate() {
        PlanCapacity.DayFacts last = new PlanCapacity.DayFacts(D,
                PlanCapacity.intervals(23 * 60, 0),
                PlanCapacity.intervals(23 * 60 + 45, 0), null, null);

        PlanCapacity.WeekCapacity result = PlanCapacity.week(List.of(last), null, 0);
        assertThat(result.days().getFirst().grossAvailableMinutes()).isEqualTo(60);
        assertThat(result.days().getFirst().occupiedMinutes()).isEqualTo(15);
        assertThat(result.netMinutes()).isEqualTo(45);

        PlanCapacity.DayFacts next = new PlanCapacity.DayFacts(D.plusDays(1), null, null, null, null);
        assertThat(PlanCapacity.week(List.of(last, next), null, 0).unknownDates())
                .containsExactly(next.date().toString());
    }

    @Test
    void nonemptyMidnightSpillNeedsAnotherDate() {
        List<PlanCapacity.Interval> spill = PlanCapacity.intervals(23 * 60, 30);
        for (PlanCapacity.DayFacts facts : List.of(
                new PlanCapacity.DayFacts(D, spill, List.of(), null, null),
                new PlanCapacity.DayFacts(D, List.of(), spill, null, 0))) {
            assertThatThrownBy(() -> PlanCapacity.week(List.of(facts), null, 0))
                    .isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("needs the next date");
        }
    }

    @Test
    void dailyAndWeeklyLimitsAreHardAndNeverRelaxed() {
        List<PlanCapacity.DayFacts> days = List.of(
                day(D, 300, 180),
                day(D.plusDays(1), 300, 180),
                day(D.plusDays(2), 300, 180),
                day(D.plusDays(3), 300, 180));
        PlanCapacity.WeekCapacity week = PlanCapacity.week(days, 600, 700);

        assertThat(week.netMinutes()).isEqualTo(600);
        assertThat(week.unscheduledMinutes()).isEqualTo(100);
        assertThat(week.complete()).isTrue();
        assertThat(week.conflicts()).anyMatch(c -> c.startsWith("WEEKLY_LIMIT_CLAMPED"));
        assertThat(week.conflicts()).anyMatch(c -> c.startsWith("INSUFFICIENT_CAPACITY"));
        assertThat(week.days()).allMatch(d -> d.netMinutes() <= 180);
    }

    @Test
    void eachPreviewWeekIsCappedFromTheRequestedStartAcrossNewYear() {
        LocalDate from = LocalDate.of(2026, 12, 27);
        List<PlanCapacity.DayFacts> days = IntStream.range(0, 31)
                .mapToObj(offset -> day(from.plusDays(offset), 100, null)).toList();

        PlanCapacity.WeekCapacity result = PlanCapacity.week(days, 600, 2800);

        assertThat(result.weeks()).hasSize(5);
        assertThat(result.weeks().getFirst()).isEqualTo(new PlanCapacity.WeekWindow(
                from, LocalDate.of(2027, 1, 2), 600, true));
        assertThat(result.weeks().get(1).from()).isEqualTo(LocalDate.of(2027, 1, 3));
        assertThat(result.weeks()).extracting(PlanCapacity.WeekWindow::netMinutes)
                .containsExactly(600L, 600L, 600L, 600L, 300L);
        assertThat(result.netMinutes()).isEqualTo(2700);
        assertThat(result.unscheduledMinutes()).isEqualTo(100);
        assertThat(result.conflicts()).filteredOn(c -> c.startsWith("WEEKLY_LIMIT_CLAMPED"))
                .hasSize(4);
    }

    @Test
    void duplicateDatesAreRejectedInsteadOfDoubleCounted() {
        // R9-01: two entries for the same date must not sum 360 minutes.
        List<PlanCapacity.DayFacts> duplicated = List.of(
                day(D, 180, null), day(D, 180, null));
        assertThatThrownBy(() -> PlanCapacity.week(duplicated, null, 0))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("duplicate date");
    }

    @Test
    void nonContiguousDatesAreRejected() {
        assertThatThrownBy(() -> PlanCapacity.week(
                List.of(day(D, 60, null), day(D.plusDays(2), 60, null)), null, 0))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("contiguous");
    }

    @Test
    void extremeValuesAreBoundedAndCannotOverflow() {
        // R9-02: two huge budget-only days must not wrap int totals negative.
        PlanCapacity.DayFacts huge = new PlanCapacity.DayFacts(
                D, List.of(), List.of(), null, Integer.MAX_VALUE);
        assertThatThrownBy(() -> PlanCapacity.day(huge))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("<= 1440");

        PlanCapacity.DayFacts maxLimit = new PlanCapacity.DayFacts(
                D, List.of(), List.of(), Integer.MAX_VALUE, 60);
        assertThatThrownBy(() -> PlanCapacity.day(maxLimit))
                .isInstanceOf(IllegalArgumentException.class);

        assertThatThrownBy(() -> PlanCapacity.week(
                List.of(day(D, 60, null), day(D.plusDays(1), 60, null)),
                Integer.MAX_VALUE, 0))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("weeklyLimit");
    }

    @Test
    void unknownDaysProduceIncompleteLowerBoundNotDefinitiveInfeasibility() {
        // R9-03: day 1 known 60, day 2 unknown; requesting 1000 must not emit
        // a definitive INSUFFICIENT_CAPACITY.
        PlanCapacity.DayFacts known = new PlanCapacity.DayFacts(
                D, List.of(), List.of(), null, 60);
        PlanCapacity.DayFacts unknown = new PlanCapacity.DayFacts(
                D.plusDays(1), List.of(), List.of(), null, null);

        PlanCapacity.WeekCapacity week = PlanCapacity.week(
                List.of(known, unknown), null, 1000);
        assertThat(week.complete()).isFalse();
        assertThat(week.unknownDates()).containsExactly(D.plusDays(1).toString());
        assertThat(week.netMinutes()).isEqualTo(60); // known lower bound
        assertThat(week.conflicts()).noneMatch(c -> c.startsWith("INSUFFICIENT_CAPACITY"));
        assertThat(week.conflicts()).anyMatch(c -> c.startsWith("POSSIBLE_SHORTFALL"));
    }

    @Test
    void secondPrecisionIntervalsAreRejected() {
        assertThatThrownBy(() -> new PlanCapacity.Interval(
                java.time.LocalTime.of(9, 0, 30), java.time.LocalTime.of(10, 0)))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("minute-precision");
    }

    @Test
    void dailyLimitClampsAndReportsConflict() {
        PlanCapacity.DayCapacity day = PlanCapacity.day(day(D, 300, 120));
        assertThat(day.netMinutes()).isEqualTo(120);
        assertThat(day.conflicts()).anyMatch(c -> c.startsWith("DAILY_LIMIT_CLAMPED"));
    }

    @Test
    void negativeLimitsAndEmptyWeeksAreRejected() {
        assertThatThrownBy(() -> PlanCapacity.day(new PlanCapacity.DayFacts(
                D, List.of(), List.of(), -1, null)))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> PlanCapacity.week(List.of(), null, 0))
                .isInstanceOf(IllegalArgumentException.class);
    }

    private static PlanCapacity.DayFacts day(LocalDate date, int availableMinutes,
                                             Integer dailyLimit) {
        int start = 9 * 60;
        return new PlanCapacity.DayFacts(date,
                PlanCapacity.intervals(start, start + availableMinutes),
                List.of(), dailyLimit, null);
    }
}

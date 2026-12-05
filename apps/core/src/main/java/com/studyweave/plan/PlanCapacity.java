package com.studyweave.plan;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * PLAN-03 deterministic capacity arithmetic (P03-08..14 subset).
 *
 * <p>Approved rules (PLAN-03-R1 §3/§5): net capacity = union of explicit
 * availability minus fixed occupancy/hard breaks, then capped by daily/weekly
 * limits; overlaps count once; 0 and UNKNOWN are distinct; without concrete
 * windows only daily-budget minutes are known; hard constraints are never
 * relaxed.
 *
 * <p>C5-R9 hardening: duplicate dates are rejected (no double counting); all
 * totals use checked {@code long} arithmetic with physical bounds; a week with
 * any unknown day is reported as an incomplete lower bound and MUST NOT emit a
 * definitive INSUFFICIENT_CAPACITY conclusion; crossing-midnight intervals
 * are split automatically for BOTH availability and occupancy.
 *
 * <p>Pure arithmetic on caller facts: no schedule generation, no optimality
 * claim, no persistence. Time zones/DST, calendar exceptions and task ordering
 * remain separate slices.
 */
public final class PlanCapacity {

    private static final int DAYS_PER_WEEK = 7;

    /** A day has at most 24h; limits above a week are rejected as implausible. */
    public static final int MAX_DAY_MINUTES = 24 * 60;
    public static final int MAX_WEEK_MINUTES = DAYS_PER_WEEK * MAX_DAY_MINUTES;
    public static final int MAX_DAYS = 31;

    private PlanCapacity() {
    }

    /**
     * A local-time interval. End before start means it crosses midnight and is
     * split into [start,24:00) on its anchor date and a nonempty [00:00,end)
     * on the next date for both availability and occupancy. The capacity
     * contract uses whole minutes.
     */
    public record Interval(LocalTime start, LocalTime end, boolean endOfDay) {
        public Interval {
            if (start == null || end == null) {
                throw new IllegalArgumentException("interval needs start and end");
            }
            if (!endOfDay && start.equals(end)) {
                throw new IllegalArgumentException("interval must have distinct start/end");
            }
            if (start.getSecond() != 0 || start.getNano() != 0
                    || end.getSecond() != 0 || end.getNano() != 0) {
                throw new IllegalArgumentException("interval times must be minute-precision HH:MM");
            }
        }

        /** Regular same-day or crossing interval. */
        public Interval(LocalTime start, LocalTime end) {
            this(start, end, false);
        }

        /** [start,24:00) marker for the pre-midnight half of a crossing interval. */
        public static Interval toEndOfDay(LocalTime start) {
            return new Interval(start, LocalTime.MIDNIGHT, true);
        }

        boolean crossesMidnight() {
            return !endOfDay && end.isBefore(start);
        }
    }

    public record DayFacts(
            LocalDate date,
            List<Interval> available,
            List<Interval> occupied,
            Integer dailyLimit,
            Integer dailyBudget) {
    }

    public record DayCapacity(
            LocalDate date,
            long grossAvailableMinutes,
            long occupiedMinutes,
            long netBeforeLimitMinutes,
            Integer dailyLimitMinutes,
            long netMinutes,
            boolean concreteWindows,
            boolean unknown,
            List<String> conflicts) {
    }

    public record WeekWindow(LocalDate from, LocalDate to, long netMinutes, boolean complete) {
    }

    /**
     * @param complete false when at least one day is UNKNOWN: {@code netMinutes}
     *                 is then a known lower bound and no definitive
     *                 infeasibility conclusion is emitted
     */
    public record WeekCapacity(
            LocalDate from,
            LocalDate to,
            List<DayCapacity> days,
            List<WeekWindow> weeks,
            Integer weeklyLimitMinutes,
            long netMinutes,
            long requestedMinutes,
            long unscheduledMinutes,
            boolean complete,
            List<String> unknownDates,
            List<String> conflicts) {
    }

    /** Compute one day's capacity without applying the weekly cap. */
    public static DayCapacity day(DayFacts facts) {
        if (facts == null || facts.date() == null) {
            throw new IllegalArgumentException("each day needs a date");
        }
        requireNonNegative(facts.dailyLimit(), "dailyLimit");
        requireNonNegative(facts.dailyBudget(), "dailyBudget");
        if (facts.dailyLimit() != null && facts.dailyLimit() > MAX_DAY_MINUTES) {
            throw new IllegalArgumentException("dailyLimit must be <= 1440 minutes");
        }
        if (facts.dailyBudget() != null && facts.dailyBudget() > MAX_DAY_MINUTES) {
            throw new IllegalArgumentException("dailyBudget must be <= 1440 minutes");
        }

        List<Interval> available = facts.available() == null ? List.of() : facts.available();
        List<Interval> occupied = facts.occupied() == null ? List.of() : facts.occupied();
        boolean concrete = !available.isEmpty();
        boolean unknown = !concrete && facts.dailyBudget() == null;

        List<String> conflicts = new ArrayList<>();
        long gross = 0;
        long occupiedMinutes = 0;
        long netBeforeLimit = 0;
        long net = 0;

        if (concrete) {
            gross = unionMinutes(available);
            occupiedMinutes = overlapMinutes(available, occupied);
            netBeforeLimit = Math.max(0, gross - occupiedMinutes);
            net = netBeforeLimit;
            if (facts.dailyBudget() != null && facts.dailyBudget() > net) {
                conflicts.add("BUDGET_EXCEEDS_WINDOWS:" + facts.date()
                        + ":" + facts.dailyBudget() + ">" + net);
            }
        } else if (facts.dailyBudget() != null) {
            // Only a daily minute budget is known; no concrete start/end exists.
            net = facts.dailyBudget();
            netBeforeLimit = net;
        }

        if (facts.dailyLimit() != null && net > facts.dailyLimit()) {
            conflicts.add("DAILY_LIMIT_CLAMPED:" + facts.date()
                    + ":" + net + ">" + facts.dailyLimit());
            net = facts.dailyLimit();
        }
        return new DayCapacity(facts.date(), gross, occupiedMinutes,
                netBeforeLimit, facts.dailyLimit(), net,
                concrete, unknown, List.copyOf(conflicts));
    }

    /**
     * Apply the net cap to each seven-date preview window, starting with the
     * earliest supplied date. A final partial window has the same upper limit.
     * Days are sorted and must be contiguous with one entry per date.
     */
    public static WeekCapacity week(List<DayFacts> days, Integer weeklyLimitMinutes,
                                    long requestedMinutes) {
        if (days == null || days.isEmpty()) {
            throw new IllegalArgumentException("at least one day is required");
        }
        if (days.size() > MAX_DAYS) {
            throw new IllegalArgumentException("at most 31 days per preview");
        }
        requireNonNegative(weeklyLimitMinutes, "weeklyLimit");
        if (weeklyLimitMinutes != null && weeklyLimitMinutes > MAX_WEEK_MINUTES) {
            throw new IllegalArgumentException("weeklyLimit must be <= 10080 minutes");
        }
        if (requestedMinutes < 0 || requestedMinutes > 1_000_000L) {
            throw new IllegalArgumentException("requestedMinutes is out of range");
        }

        List<DayFacts> sorted = new ArrayList<>(days);
        sorted.sort(Comparator.comparing(DayFacts::date));
        Set<LocalDate> seen = new HashSet<>();
        LocalDate previous = null;
        for (DayFacts facts : sorted) {
            if (facts == null || facts.date() == null) {
                throw new IllegalArgumentException("each day needs a date");
            }
            if (!seen.add(facts.date())) {
                throw new IllegalArgumentException(
                        "duplicate date in capacity input: " + facts.date());
            }
            if (previous != null && !facts.date().equals(previous.plusDays(1))) {
                throw new IllegalArgumentException(
                        "capacity days must be contiguous; gap after " + previous);
            }
            previous = facts.date();
        }

        List<String> conflicts = new ArrayList<>();
        List<DayFacts> normalized = splitMidnightPortions(sorted);
        List<DayCapacity> computed = new ArrayList<>();
        List<String> unknownDates = new ArrayList<>();
        for (DayFacts facts : normalized) {
            DayCapacity capacity = day(facts);
            computed.add(capacity);
            conflicts.addAll(capacity.conflicts());
            if (capacity.unknown()) unknownDates.add(capacity.date().toString());
        }

        List<WeekWindow> weeks = new ArrayList<>();
        long capped = 0;
        for (int start = 0; start < computed.size(); start += DAYS_PER_WEEK) {
            int end = Math.min(start + DAYS_PER_WEEK, computed.size());
            List<DayCapacity> window = computed.subList(start, end);
            LocalDate from = window.getFirst().date();
            LocalDate to = window.getLast().date();
            long net = 0;
            boolean windowComplete = true;
            for (DayCapacity capacity : window) {
                net = Math.addExact(net, capacity.netMinutes());
                windowComplete &= !capacity.unknown();
            }
            if (weeklyLimitMinutes != null && net > weeklyLimitMinutes) {
                String clamp = "WEEKLY_LIMIT_CLAMPED:" + net + ">" + weeklyLimitMinutes;
                if (computed.size() > DAYS_PER_WEEK) clamp += ":" + from + ".." + to;
                conflicts.add(clamp);
                net = weeklyLimitMinutes;
            }
            weeks.add(new WeekWindow(from, to, net, windowComplete));
            capped = Math.addExact(capped, net);
        }

        boolean complete = unknownDates.isEmpty();
        long unscheduled = Math.max(0, requestedMinutes - capped);
        if (unscheduled > 0) {
            if (complete) {
                conflicts.add("INSUFFICIENT_CAPACITY:requested=" + requestedMinutes
                        + ",available=" + capped + ",unscheduled=" + unscheduled);
            } else {
                conflicts.add("POSSIBLE_SHORTFALL_UNKNOWN_DAYS:requested=" + requestedMinutes
                        + ",knownLowerBound=" + capped + ",unknownDates=" + unknownDates.size());
            }
        }
        return new WeekCapacity(computed.get(0).date(), computed.get(computed.size() - 1).date(),
                List.copyOf(computed), List.copyOf(weeks), weeklyLimitMinutes, capped,
                requestedMinutes, unscheduled, complete, List.copyOf(unknownDates),
                List.copyOf(conflicts));
    }

    /**
     * Move nonempty post-midnight portions onto the following day's facts.
     * A window extending past the requested range needs the next date.
     */
    private static List<DayFacts> splitMidnightPortions(List<DayFacts> sorted) {
        List<DayFacts> out = new ArrayList<>();
        List<Interval> nextAvailable = new ArrayList<>();
        List<Interval> nextOccupied = new ArrayList<>();
        for (DayFacts facts : sorted) {
            List<Interval> available = nextAvailable;
            List<Interval> occupied = nextOccupied;
            nextAvailable = new ArrayList<>();
            nextOccupied = new ArrayList<>();
            splitIntervals(facts.available(), available, nextAvailable);
            splitIntervals(facts.occupied(), occupied, nextOccupied);
            out.add(new DayFacts(facts.date(), available, occupied,
                    facts.dailyLimit(), facts.dailyBudget()));
        }
        if (!nextAvailable.isEmpty() || !nextOccupied.isEmpty()) {
            throw new IllegalArgumentException(
                    "cross-midnight interval on last day needs the next date in range");
        }
        return out;
    }

    private static void splitIntervals(List<Interval> intervals, List<Interval> current,
                                       List<Interval> next) {
        if (intervals == null) return;
        for (Interval interval : intervals) {
            if (!interval.crossesMidnight()) {
                current.add(interval);
                continue;
            }
            current.add(Interval.toEndOfDay(interval.start()));
            if (!interval.end().equals(LocalTime.MIDNIGHT)) {
                next.add(new Interval(LocalTime.MIDNIGHT, interval.end()));
            }
        }
    }

    /** Union of interval minutes on ONE date, including midnight-split halves. */
    static long unionMinutes(List<Interval> intervals) {
        return mergedTotal(mergedRanges(intervals));
    }

    /** Availability minutes covered by occupancy; both are split at midnight. */
    static long overlapMinutes(List<Interval> available, List<Interval> occupied) {
        List<long[]> avail = mergedRanges(available);
        List<long[]> busy = mergedRanges(occupied);
        long total = 0;
        int i = 0;
        int j = 0;
        while (i < avail.size() && j < busy.size()) {
            long lo = Math.max(avail.get(i)[0], busy.get(j)[0]);
            long hi = Math.min(avail.get(i)[1], busy.get(j)[1]);
            if (lo < hi) total += hi - lo;
            if (avail.get(i)[1] < busy.get(j)[1]) i++;
            else j++;
        }
        return total;
    }

    /** Normalize intervals to [0,1440) ranges on a single date. */
    private static List<long[]> rangesOn(List<Interval> intervals) {
        List<long[]> out = new ArrayList<>();
        for (Interval interval : intervals) {
            int start = minuteOfDay(interval.start());
            int end = minuteOfDay(interval.end());
            if (interval.crossesMidnight()) {
                // Pre-midnight half only; week() moves the other half to next day.
                out.add(new long[]{start, MAX_DAY_MINUTES});
            } else if (interval.endOfDay()) {
                out.add(new long[]{start, MAX_DAY_MINUTES});
            } else {
                out.add(new long[]{start, end});
            }
        }
        return out;
    }

    private static List<long[]> mergedRanges(List<Interval> intervals) {
        List<long[]> ranges = rangesOn(intervals);
        ranges.sort(Comparator.comparingLong(r -> r[0]));
        List<long[]> merged = new ArrayList<>();
        for (long[] r : ranges) {
            if (merged.isEmpty() || r[0] > merged.get(merged.size() - 1)[1]) {
                merged.add(new long[]{r[0], r[1]});
            } else {
                long[] last = merged.get(merged.size() - 1);
                last[1] = Math.max(last[1], r[1]);
            }
        }
        return merged;
    }

    private static long mergedTotal(List<long[]> ranges) {
        ranges.sort(Comparator.comparingLong(r -> r[0]));
        long total = 0;
        long start = -1;
        long end = -1;
        for (long[] range : ranges) {
            if (start < 0) {
                start = range[0];
                end = range[1];
            } else if (range[0] <= end) {
                end = Math.max(end, range[1]);
            } else {
                total += end - start;
                start = range[0];
                end = range[1];
            }
        }
        if (start >= 0) total += end - start;
        return total;
    }

    private static int minuteOfDay(LocalTime time) {
        return time.getHour() * 60 + time.getMinute();
    }

    private static void requireNonNegative(Integer value, String name) {
        if (value != null && value < 0) {
            throw new IllegalArgumentException(name + " must be >= 0");
        }
    }

    /** Build same-day intervals from minute pairs; convenience for tests. */
    public static List<Interval> intervals(int... startEndMinutes) {
        if (startEndMinutes.length % 2 != 0) {
            throw new IllegalArgumentException("start/end pairs required");
        }
        List<Interval> out = new ArrayList<>();
        for (int i = 0; i < startEndMinutes.length; i += 2) {
            int start = startEndMinutes[i];
            int end = startEndMinutes[i + 1];
            out.add(new Interval(LocalTime.of(start / 60, start % 60),
                    LocalTime.of(end / 60, end % 60)));
        }
        return List.copyOf(out);
    }

    /** Stable map form for JSON/API responses. */
    public static Map<String, Object> toMap(WeekCapacity week) {
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("from", week.from().toString());
        out.put("to", week.to().toString());
        out.put("weekly_limit_minutes", week.weeklyLimitMinutes());
        out.put("net_minutes", week.netMinutes());
        out.put("requested_minutes", week.requestedMinutes());
        out.put("unscheduled_minutes", week.unscheduledMinutes());
        out.put("complete", week.complete());
        out.put("unknown_dates", week.unknownDates());
        out.put("conflicts", week.conflicts());
        out.put("weeks", week.weeks().stream().map(window -> Map.of(
                "from", window.from().toString(), "to", window.to().toString(),
                "net_minutes", window.netMinutes(), "complete", window.complete())).toList());
        List<Map<String, Object>> days = new ArrayList<>();
        for (DayCapacity d : week.days()) {
            Map<String, Object> day = new LinkedHashMap<>();
            day.put("date", d.date().toString());
            day.put("gross_available_minutes", d.grossAvailableMinutes());
            day.put("occupied_minutes", d.occupiedMinutes());
            day.put("net_before_limit_minutes", d.netBeforeLimitMinutes());
            day.put("daily_limit_minutes", d.dailyLimitMinutes());
            day.put("net_minutes", d.netMinutes());
            day.put("concrete_windows", d.concreteWindows());
            day.put("unknown", d.unknown());
            day.put("conflicts", d.conflicts());
            days.add(day);
        }
        out.put("days", days);
        return out;
    }
}

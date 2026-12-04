package com.studyweave.plan;

import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * PLAN-03 deterministic capacity arithmetic (P03-08..14 subset).
 *
 * <p>Approved product rules from PLAN-03-R1 §3/§5:
 * <ul>
 *   <li>net capacity = union of explicitly available intervals minus fixed
 *       occupancy, hard breaks and required transition time, then capped by
 *       the user's daily/weekly net study limits;</li>
 *   <li>overlapping intervals count once;</li>
 *   <li>0 (explicitly no time) and UNKNOWN (no information) are different;</li>
 *   <li>without concrete intervals only daily-budget minutes are known and no
 *       start/end time may be claimed;</li>
 *   <li>an interval crossing midnight is split across the two local dates;</li>
 *   <li>hard constraints are never relaxed by the planner.</li>
 * </ul>
 *
 * <p>This is pure arithmetic on caller-supplied facts. It does not generate a
 * schedule, claim optimality, or touch the database. Time zones/DST, calendar
 * exceptions, task ordering and feasibility classification are separate
 * slices and intentionally NOT implemented here.
 */
public final class PlanCapacity {

    private PlanCapacity() {
    }

    /** A local-time interval; end may be before start to mean crossing midnight. */
    public record Interval(LocalTime start, LocalTime end) {
        public Interval {
            if (start == null || end == null || start.equals(end)) {
                throw new IllegalArgumentException("interval must have distinct start/end");
            }
        }

        boolean crossesMidnight() {
            return end.isBefore(start);
        }

        int minutesOn(LocalDate date, LocalDate anchor) {
            if (!crossesMidnight()) {
                return anchor.equals(date) ? (int) Duration.between(start, end).toMinutes() : 0;
            }
            if (date.equals(anchor)) {
                return (int) Duration.between(start, LocalTime.MAX).toMinutes() + 1; // to 24:00
            }
            if (date.equals(anchor.plusDays(1))) {
                return minuteOfDay(end);
            }
            return 0;
        }
    }

    /**
     * One day's facts.
     *
     * <p>Every interval is interpreted on {@link #date()}; a crossing interval
     * contributes its pre-midnight portion to THIS day only. The post-midnight
     * portion must be supplied as an explicit [00:00,end] exception on the next
     * day (P03-12: 23:30–00:30 gives 30 minutes on each date).
     *
     * @param available   explicitly chosen availability intervals; empty means
     *                    "no concrete window" when {@code dailyBudgetMinutes}
     *                    is set, not "all day"
     * @param occupied    fixed classes, hard breaks, transitions (subtracted)
     * @param dailyLimit  explicit daily net cap; null = no cap supplied
     * @param dailyBudget explicit net budget when windows are unknown; null =
     *                    unknown (distinct from 0)
     */
    public record DayFacts(
            LocalDate date,
            List<Interval> available,
            List<Interval> occupied,
            Integer dailyLimit,
            Integer dailyBudget) {
    }

    public record DayCapacity(
            LocalDate date,
            int grossAvailableMinutes,
            int occupiedMinutes,
            int netBeforeLimitMinutes,
            Integer dailyLimitMinutes,
            int netMinutes,
            boolean concreteWindows,
            boolean unknown,
            List<String> conflicts) {
    }

    public record WeekCapacity(
            LocalDate from,
            LocalDate to,
            List<DayCapacity> days,
            Integer weeklyLimitMinutes,
            int netMinutes,
            int scheduledOrRequestedMinutes,
            int unscheduledMinutes,
            List<String> conflicts) {
    }

    /** Compute one day's capacity without applying the weekly cap. */
    public static DayCapacity day(DayFacts facts) {
        List<Interval> available = facts.available() == null ? List.of() : facts.available();
        List<Interval> occupied = facts.occupied() == null ? List.of() : facts.occupied();
        boolean concrete = !available.isEmpty();
        boolean unknown = !concrete && facts.dailyBudget() == null;

        List<String> conflicts = new ArrayList<>();
        int gross = concrete ? unionMinutes(available, facts.date()) : 0;
        int occupiedMinutes = concrete ? overlapMinutes(available, occupied, facts.date()) : 0;
        int netBeforeLimit = Math.max(0, gross - occupiedMinutes);
        int net = netBeforeLimit;

        if (!concrete && facts.dailyBudget() != null) {
            // Only a daily minute budget is known; no concrete start/end exists.
            net = Math.max(0, facts.dailyBudget());
        }
        if (facts.dailyLimit() != null) {
            if (facts.dailyLimit() < 0) throw new IllegalArgumentException("dailyLimit must be >= 0");
            if (net > facts.dailyLimit()) {
                conflicts.add("DAILY_LIMIT_CLAMPED:" + facts.date()
                        + ":" + net + ">" + facts.dailyLimit());
                net = facts.dailyLimit();
            }
        }
        if (facts.dailyBudget() != null && facts.dailyBudget() < 0) {
            throw new IllegalArgumentException("dailyBudget must be >= 0");
        }
        if (facts.dailyBudget() != null && concrete && facts.dailyBudget() > net) {
            conflicts.add("BUDGET_EXCEEDS_WINDOWS:" + facts.date()
                    + ":" + facts.dailyBudget() + ">" + net);
        }
        return new DayCapacity(facts.date(), gross, occupiedMinutes,
                netBeforeLimit, facts.dailyLimit(), net,
                concrete, unknown, List.copyOf(conflicts));
    }

    /**
     * Apply the weekly net cap across days in order. A requested/scheduled
     * amount above the capped total is reported as unscheduled minutes, never
     * silently squeezed into unavailable time.
     */
    public static WeekCapacity week(List<DayFacts> days, Integer weeklyLimitMinutes,
                                    int requestedMinutes) {
        if (days == null || days.isEmpty()) {
            throw new IllegalArgumentException("at least one day is required");
        }
        if (weeklyLimitMinutes != null && weeklyLimitMinutes < 0) {
            throw new IllegalArgumentException("weeklyLimit must be >= 0");
        }
        List<DayCapacity> computed = new ArrayList<>();
        List<String> conflicts = new ArrayList<>();
        int total = 0;
        for (DayFacts facts : days) {
            DayCapacity capacity = day(facts);
            computed.add(capacity);
            total += capacity.netMinutes();
            conflicts.addAll(capacity.conflicts());
        }
        int capped = total;
        if (weeklyLimitMinutes != null && total > weeklyLimitMinutes) {
            conflicts.add("WEEKLY_LIMIT_CLAMPED:" + total + ">" + weeklyLimitMinutes);
            capped = weeklyLimitMinutes;
        }
        int unscheduled = Math.max(0, requestedMinutes - capped);
        if (unscheduled > 0) {
            conflicts.add("INSUFFICIENT_CAPACITY:requested=" + requestedMinutes
                    + ",available=" + capped + ",unscheduled=" + unscheduled);
        }
        computed.sort(Comparator.comparing(DayCapacity::date));
        return new WeekCapacity(computed.get(0).date(), computed.get(computed.size() - 1).date(),
                List.copyOf(computed), weeklyLimitMinutes, capped,
                requestedMinutes, unscheduled, List.copyOf(conflicts));
    }

    /**
     * Total minutes of the union of intervals on one date. Overlapping
     * availability (including two halves of a midnight split) counts once.
     */
    static int unionMinutes(List<Interval> intervals, LocalDate date) {
        List<int[]> ranges = rangesOn(intervals, date);
        ranges.sort(Comparator.comparingInt(r -> r[0]));
        int total = 0;
        int start = -1;
        int end = -1;
        for (int[] range : ranges) {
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

    /** Minutes of availability actually covered by occupancy (intersection union). */
    static int overlapMinutes(List<Interval> available, List<Interval> occupied, LocalDate date) {
        List<int[]> avail = mergedRanges(available, date);
        List<int[]> busy = mergedRanges(occupied, date);
        int total = 0;
        int i = 0;
        int j = 0;
        while (i < avail.size() && j < busy.size()) {
            int lo = Math.max(avail.get(i)[0], busy.get(j)[0]);
            int hi = Math.min(avail.get(i)[1], busy.get(j)[1]);
            if (lo < hi) total += hi - lo;
            if (avail.get(i)[1] < busy.get(j)[1]) i++;
            else j++;
        }
        return total;
    }

    private static List<int[]> mergedRanges(List<Interval> intervals, LocalDate date) {
        List<int[]> ranges = rangesOn(intervals, date);
        ranges.sort(Comparator.comparingInt(r -> r[0]));
        List<int[]> merged = new ArrayList<>();
        for (int[] r : ranges) {
            if (merged.isEmpty() || r[0] > merged.get(merged.size() - 1)[1]) {
                merged.add(new int[]{r[0], r[1]});
            } else {
                int[] last = merged.get(merged.size() - 1);
                last[1] = Math.max(last[1], r[1]);
            }
        }
        return merged;
    }

    /** Convert intervals to [startMinute, endMinute) ranges on this date. */
    private static List<int[]> rangesOn(List<Interval> intervals, LocalDate date) {
        List<int[]> out = new ArrayList<>();
        for (Interval interval : intervals) {
            if (!interval.crossesMidnight()) {
                out.add(new int[]{minuteOfDay(interval.start()), minuteOfDay(interval.end())});
            } else {
                // Only the pre-midnight half belongs to this date; the next
                // date's post-midnight half is supplied as its own exception.
                out.add(new int[]{minuteOfDay(interval.start()), 24 * 60});
            }
        }
        return out;
    }

    private static int minuteOfDay(LocalTime time) {
        return time.getHour() * 60 + time.getMinute();
    }

    /** Convenience: build a day from minute ranges already local to that date. */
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

    /** Stable map form for JSON/API responses without exposing records directly. */
    public static Map<String, Object> toMap(WeekCapacity week) {
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("from", week.from().toString());
        out.put("to", week.to().toString());
        out.put("weekly_limit_minutes", week.weeklyLimitMinutes());
        out.put("net_minutes", week.netMinutes());
        out.put("requested_minutes", week.scheduledOrRequestedMinutes());
        out.put("unscheduled_minutes", week.unscheduledMinutes());
        out.put("conflicts", week.conflicts());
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

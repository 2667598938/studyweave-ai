package com.studyweave.plan.web;

import com.studyweave.a1.A1Exception;
import com.studyweave.a1.AuthService;
import com.studyweave.plan.PlanCapacity;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.web.bind.annotation.CookieValue;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.time.LocalTime;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * PLAN-03 read-only capacity preview.
 *
 * <p>The caller supplies explicit availability/occupancy facts; Core returns
 * the deterministic net minutes and hard-limit conflicts. The weekly cap
 * applies to each seven-date window anchored on the earliest supplied date.
 * Nothing is stored,
 * no schedule is generated, and unknown windows are reported as unknown
 * rather than treated as all-day availability. This is the arithmetic core
 * that a later draft-preview UI can use; it is NOT plan activation.
 */
@RestController
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
@RequestMapping("/plan/capacity")
public class PlanCapacityController {

    private static final String COOKIE = "sw_a1_session";
    private final AuthService auth;

    public PlanCapacityController(AuthService auth) {
        this.auth = auth;
    }

    public record IntervalInput(String start, String end) {
    }

    public record DayInput(
            String date,
            List<IntervalInput> available,
            List<IntervalInput> occupied,
            Integer dailyLimitMinutes,
            Integer dailyBudgetMinutes) {
    }

    public record WeekRequest(
            List<DayInput> days,
            Integer weeklyLimitMinutes,
            Integer requestedMinutes) {
    }

    @PostMapping("/preview")
    public Map<String, Object> preview(
            @CookieValue(name = COOKIE, required = false) String secret,
            @RequestBody WeekRequest request) {
        auth.requireUserId(secret);
        if (request == null || request.days() == null || request.days().isEmpty()) {
            throw new A1Exception("INVALID_REQUEST", "days is required", 400);
        }
        if (request.days().size() > PlanCapacity.MAX_DAYS) {
            throw new A1Exception("INVALID_REQUEST", "at most 31 days per preview", 400);
        }
        long requested = request.requestedMinutes() == null ? 0 : request.requestedMinutes();
        if (requested < 0 || requested > 1_000_000L) {
            throw new A1Exception("INVALID_REQUEST", "requested_minutes is out of range", 400);
        }
        List<PlanCapacity.DayFacts> days = new ArrayList<>();
        for (DayInput input : request.days()) {
            days.add(toFacts(input));
        }
        try {
            return PlanCapacity.toMap(PlanCapacity.week(
                    days, request.weeklyLimitMinutes(), requested));
        } catch (IllegalArgumentException invalid) {
            throw new A1Exception("INVALID_REQUEST", invalid.getMessage(), 400);
        }
    }

    private static PlanCapacity.DayFacts toFacts(DayInput input) {
        if (input == null || input.date() == null) {
            throw new A1Exception("INVALID_REQUEST", "each day needs a date", 400);
        }
        LocalDate date;
        try {
            date = LocalDate.parse(input.date());
        } catch (DateTimeParseException badDate) {
            throw new A1Exception("INVALID_REQUEST", "date must be ISO YYYY-MM-DD", 400);
        }
        return new PlanCapacity.DayFacts(date,
                intervals(input.available()), intervals(input.occupied()),
                input.dailyLimitMinutes(), input.dailyBudgetMinutes());
    }

    private static List<PlanCapacity.Interval> intervals(List<IntervalInput> inputs) {
        if (inputs == null) return List.of();
        List<PlanCapacity.Interval> out = new ArrayList<>();
        for (IntervalInput input : inputs) {
            if (input == null || input.start() == null || input.end() == null) {
                throw new A1Exception("INVALID_REQUEST", "interval needs start and end", 400);
            }
            try {
                out.add(new PlanCapacity.Interval(
                        LocalTime.parse(input.start()), LocalTime.parse(input.end())));
            } catch (DateTimeParseException | IllegalArgumentException badTime) {
                throw new A1Exception("INVALID_REQUEST",
                        "interval times must be HH:MM and distinct", 400);
            }
        }
        return List.copyOf(out);
    }
}

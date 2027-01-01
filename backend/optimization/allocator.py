
"""Deadline-constrained daily academic workload allocation."""

from dataclasses import dataclass
from datetime import date, datetime, time

import pulp

from backend.optimization.capacity import calculate_capacity


@dataclass(frozen=True)
class Assessment:
    id: str
    deadline: datetime
    remaining_minutes: int


@dataclass(frozen=True)
class DayAvailability:
    date: date
    start: datetime
    end: datetime
    daily_limit_minutes: int
    busy: tuple[tuple[datetime, datetime], ...] = ()
    studied_minutes: int = 0
    max_continuous_minutes: int = 90
    break_minutes: int = 15


@dataclass(frozen=True)
class Allocation:
    assessment_id: str
    date: date
    minutes: int


@dataclass
class AllocationResult:
    status: str
    allocations: list[Allocation]
    daily_capacity: dict[date, int]
    shortfall: dict[str, int]
    pending: dict[str, int]
    total_required_minutes: int
    total_allocated_minutes: int
    total_unallocated_minutes: int
    peak_utilization: float


def capacity_for_day(
    day: DayAvailability,
    deadline: datetime | None = None,
) -> int:
    """Calculate capacity, optionally restricted by a deadline."""

    end = day.end

    if deadline is not None:
        end = min(end, deadline)

    result = calculate_capacity(
        start=day.start,
        end=end,
        busy=list(day.busy),
        daily_limit_minutes=day.daily_limit_minutes,
        studied_minutes=day.studied_minutes,
        max_continuous=day.max_continuous_minutes,
        break_minutes=day.break_minutes,
    )

    return result.usable_minutes


def validate_inputs(
    assessments: list[Assessment],
    days: list[DayAvailability],
) -> None:
    """Reject malformed optimization inputs."""

    ids = [item.id for item in assessments]

    if len(ids) != len(set(ids)):
        raise ValueError("Assessment IDs must be unique")

    dates = [day.date for day in days]

    if len(dates) != len(set(dates)):
        raise ValueError("Planning dates must be unique")

    for item in assessments:
        if not item.id:
            raise ValueError("Assessment ID cannot be empty")

        if (
            type(item.remaining_minutes) is not int
            or item.remaining_minutes < 0
        ):
            raise ValueError(
                "Remaining preparation must be a non-negative integer"
            )

        if item.deadline.tzinfo is not None:
            raise ValueError(
                "Convert deadlines to local naive datetimes first"
            )

    for day in days:
        if day.start.date() != day.date:
            raise ValueError("Study start must match planning date")

        if day.start.tzinfo is not None or day.end.tzinfo is not None:
            raise ValueError("Use local naive datetimes")

        if day.end < day.start:
            raise ValueError("Study end cannot precede study start")

        if day.end.date() != day.date:
            next_midnight = datetime.combine(
                day.date,
                time.min,
            )

            from datetime import timedelta

            next_midnight += timedelta(days=1)

            if day.end != next_midnight:
                raise ValueError(
                    "Study availability cannot extend beyond midnight"
                )

        for value in (
            day.daily_limit_minutes,
            day.studied_minutes,
            day.max_continuous_minutes,
            day.break_minutes,
        ):
            if type(value) is not int or value < 0:
                raise ValueError(
                    "Study durations must be non-negative integers"
                )

        if day.max_continuous_minutes == 0:
            raise ValueError(
                "Maximum continuous study must be positive"
            )

        for start, end in day.busy:
            if start.tzinfo is not None or end.tzinfo is not None:
                raise ValueError("Use local naive busy intervals")

            if end <= start:
                raise ValueError("Invalid busy interval")


def solve_or_raise(
    problem: pulp.LpProblem,
    solver,
    phase: str,
) -> None:
    """Solve one optimization phase and verify optimality."""

    problem.solve(solver)

    status = pulp.LpStatus[problem.status]

    if status != "Optimal":
        raise RuntimeError(
            f"Allocation failed during {phase}: {status}"
        )

    if problem.sol_status != pulp.LpSolutionOptimal:
        raise RuntimeError(
            f"Optimality not established during {phase}"
        )


def allocate_workload(
    assessments: list[Assessment],
    days: list[DayAvailability],
) -> AllocationResult:
    """Allocate remaining academic preparation across planning days."""

    validate_inputs(assessments, days)

    days = sorted(days, key=lambda day: day.date)

    assessments = sorted(
        assessments,
        key=lambda item: (item.deadline, item.id),
    )

    daily_capacity = {
        day.date: capacity_for_day(day)
        for day in days
    }

    total_required = sum(
        item.remaining_minutes
        for item in assessments
    )

    if not assessments or total_required == 0:
        return AllocationResult(
            status="OPTIMAL",
            allocations=[],
            daily_capacity=daily_capacity,
            shortfall={},
            pending={},
            total_required_minutes=total_required,
            total_allocated_minutes=0,
            total_unallocated_minutes=0,
            peak_utilization=0.0,
        )

    if not days:
        return AllocationResult(
            status="NO_PLANNING_DAYS",
            allocations=[],
            daily_capacity={},
            shortfall={},
            pending={
                item.id: item.remaining_minutes
                for item in assessments
                if item.remaining_minutes > 0
            },
            total_required_minutes=total_required,
            total_allocated_minutes=0,
            total_unallocated_minutes=total_required,
            peak_utilization=0.0,
        )

    problem = pulp.LpProblem(
        "SimPlan_Workload_Allocation",
        pulp.LpMinimize,
    )

    # Integer minutes avoid unsafe rounding of LP results.
    x = {}

    for i, item in enumerate(assessments):
        for d, day in enumerate(days):

            if day.start >= item.deadline:
                continue

            if item.remaining_minutes == 0:
                continue

            upper_bound = min(
                item.remaining_minutes,
                capacity_for_day(day, item.deadline),
            )

            if upper_bound <= 0:
                continue

            x[i, d] = pulp.LpVariable(
                f"allocation_{i}_{d}",
                lowBound=0,
                upBound=upper_bound,
                cat=pulp.LpInteger,
            )

    u = {
        i: pulp.LpVariable(
            f"unallocated_{i}",
            lowBound=0,
            upBound=item.remaining_minutes,
            cat=pulp.LpInteger,
        )
        for i, item in enumerate(assessments)
    }

    # Constraint 1: workload conservation.
    for i, item in enumerate(assessments):

        allocated = pulp.lpSum(
            x[i, d]
            for d in range(len(days))
            if (i, d) in x
        )

        problem += (
            allocated + u[i] == item.remaining_minutes,
            f"workload_{i}",
        )

    daily_totals = {}

    # Constraint 2: daily capacity.
    for d, day in enumerate(days):

        daily_totals[d] = pulp.lpSum(
            x[i, d]
            for i in range(len(assessments))
            if (i, d) in x
        )

        problem += (
            daily_totals[d] <= daily_capacity[day.date],
            f"capacity_{d}",
        )

    # Constraint 3: cumulative capacity before deadlines.
    for d, day in enumerate(days):

        deadlines = sorted({
            item.deadline
            for item in assessments
            if day.start < item.deadline < day.end
        })

        for j, deadline in enumerate(deadlines):

            required_before_deadline = pulp.lpSum(
                x[i, d]
                for i, item in enumerate(assessments)
                if (
                    (i, d) in x
                    and item.deadline <= deadline
                )
            )

            problem += (
                required_before_deadline
                <= capacity_for_day(day, deadline),
                f"deadline_capacity_{d}_{j}",
            )

    solver = pulp.PULP_CBC_CMD(msg=False)

    # Phase 1: maximize completed preparation.
    total_shortfall = pulp.lpSum(u.values())

    problem.setObjective(total_shortfall)

    solve_or_raise(
        problem,
        solver,
        "minimum shortfall",
    )

    optimal_shortfall = round(
        pulp.value(total_shortfall)
    )

    problem += (
        total_shortfall == optimal_shortfall,
        "preserve_optimal_shortfall",
    )

    # Phase 2: prefer earlier deadlines when overloaded.
    # Assessments sharing a deadline receive equal weight.
    unique_deadlines = sorted({
        item.deadline for item in assessments
    })

    deadline_weights = {
        deadline: len(unique_deadlines) - rank
        for rank, deadline in enumerate(unique_deadlines)
    }

    priority_shortfall = pulp.lpSum(
        deadline_weights[item.deadline] * u[i]
        for i, item in enumerate(assessments)
    )

    problem.setObjective(priority_shortfall)

    solve_or_raise(
        problem,
        solver,
        "deadline prioritization",
    )

    optimal_priority = round(
        pulp.value(priority_shortfall)
    )

    problem += (
        priority_shortfall == optimal_priority,
        "preserve_deadline_priority",
    )

    # Phase 3: minimize maximum daily utilization.
    peak = pulp.LpVariable(
        "peak_utilization",
        lowBound=0,
        upBound=1,
        cat=pulp.LpContinuous,
    )

    for d, day in enumerate(days):

        capacity = daily_capacity[day.date]

        if capacity > 0:
            problem += (
                daily_totals[d] <= peak * capacity,
                f"utilization_{d}",
            )

    problem.setObjective(
        pulp.lpSum([peak])
    )

    solve_or_raise(
        problem,
        solver,
        "workload balancing",
    )

    # Extract daily recommendations.
    allocations = []

    for (i, d), variable in x.items():

        minutes = round(
            variable.varValue or 0
        )

        if minutes > 0:
            allocations.append(
                Allocation(
                    assessment_id=assessments[i].id,
                    date=days[d].date,
                    minutes=minutes,
                )
            )

    allocations.sort(
        key=lambda item: (
            item.date,
            item.assessment_id,
        )
    )

    # Distinguish missed preparation from work whose
    # deadline lies beyond the current planning horizon.
    shortfall = {}
    pending = {}

    from datetime import timedelta

    horizon_end = datetime.combine(
        days[-1].date + timedelta(days=1),
        time.min,
    )

    for i, item in enumerate(assessments):

        minutes = round(u[i].varValue or 0)

        if minutes == 0:
            continue

        if item.deadline <= horizon_end:
            shortfall[item.id] = minutes
        else:
            pending[item.id] = minutes

    total_allocated = sum(
        item.minutes for item in allocations
    )

    result = AllocationResult(
        status="OPTIMAL",
        allocations=allocations,
        daily_capacity=daily_capacity,
        shortfall=shortfall,
        pending=pending,
        total_required_minutes=total_required,
        total_allocated_minutes=total_allocated,
        total_unallocated_minutes=(
            total_required - total_allocated
        ),
        peak_utilization=float(peak.varValue or 0),
    )

    validate_result(
        result,
        assessments,
        days,
    )

    return result


def validate_result(
    result: AllocationResult,
    assessments: list[Assessment],
    days: list[DayAvailability],
) -> None:
    """Independently verify the generated allocation."""

    assessment_map = {
        item.id: item
        for item in assessments
    }

    day_map = {
        day.date: day
        for day in days
    }

    for allocation in result.allocations:

        if allocation.minutes <= 0:
            raise RuntimeError("Invalid allocation duration")

        item = assessment_map[allocation.assessment_id]
        day = day_map[allocation.date]

        if day.start >= item.deadline:
            raise RuntimeError(
                "Allocation occurs after deadline"
            )

    # Verify workload conservation.
    for item in assessments:

        allocated = sum(
            allocation.minutes
            for allocation in result.allocations
            if allocation.assessment_id == item.id
        )

        unallocated = (
            result.shortfall.get(item.id, 0)
            + result.pending.get(item.id, 0)
        )

        if allocated + unallocated != item.remaining_minutes:
            raise RuntimeError(
                f"Workload mismatch for {item.id}"
            )

    # Verify daily and deadline-specific capacities.
    for day in days:

        allocations = [
            item
            for item in result.allocations
            if item.date == day.date
        ]

        total = sum(
            item.minutes
            for item in allocations
        )

        if total > capacity_for_day(day):
            raise RuntimeError(
                f"Daily capacity exceeded on {day.date}"
            )

        deadlines = {
            item.deadline
            for item in assessments
            if day.start < item.deadline < day.end
        }

        for deadline in deadlines:

            allocated_before_deadline = sum(
                item.minutes
                for item in allocations
                if assessment_map[
                    item.assessment_id
                ].deadline <= deadline
            )

            if (
                allocated_before_deadline
                > capacity_for_day(day, deadline)
            ):
                raise RuntimeError(
                    f"Deadline capacity exceeded: {deadline}"
                )

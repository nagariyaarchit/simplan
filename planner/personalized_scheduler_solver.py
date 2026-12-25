
"""Personalized scheduling using CP-SAT.

Stage 1:
    Network flow proves maximum task completion.

Stage 2:
    CP-SAT improves scheduling quality without
    reducing the optimal completion count.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import floor
from time import perf_counter

from ortools.sat.python import cp_model

from planner.preferences import (
    StudyPreferences,
    build_slot_costs,
)

from planner.flow_scheduler_solver import solve_flow

from planner.day_scheduler_solver import (
    SchedulePolicy,
    ScheduleResult,
    buffered_busy,
)

from planner.weeky_scheduler_solver import Block


@dataclass
class PersonalizedResult:
    schedule: ScheduleResult

    # Primary completion optimality.
    optimal: bool

    status: str

    # Secondary scheduling-quality optimality.
    quality_optimal: bool

    primary_slots: int
    final_slots: int

    original_cost: int
    personalized_cost: int

    primary_runtime: float
    secondary_runtime: float


def _local_naive(value):
    if value.tzinfo is not None:
        return value.astimezone().replace(tzinfo=None)

    return value


def _extract_assignments(blocks, delta):
    """Convert study blocks into task-slot assignments."""

    assignments = set()

    for block in blocks:
        t = block.start

        while t < block.end:
            assignments.add(
                (block.occurrence_index, t)
            )

            t += delta

    return assignments


def _group_blocks(assignments, occurrences, delta):
    """Merge consecutive slots of the same task."""

    blocks = []

    for k, t in sorted(
        assignments,
        key=lambda item: item[1],
    ):
        if (
            blocks
            and blocks[-1].occurrence_index == k
            and blocks[-1].end == t
        ):
            blocks[-1].end = t + delta

        else:
            blocks.append(
                Block(
                    occurrences[k].name,
                    t,
                    t + delta,
                    k,
                )
            )

    return blocks


def solve_personalized(
    occurrences,
    hours_available,
    busy,
    google_events=None,
    preferences=None,
    policy=None,
    now=None,
    days_ahead=14,
):
    """
    Produce a personalized schedule while preserving
    the globally optimal primary completion count.
    """

    preferences = preferences or StudyPreferences()
    preferences.validate()

    now = _local_naive(now or datetime.now())

    # Both solvers must use the same study window.
    if policy is None:
        policy = SchedulePolicy(
            day_start=preferences.day_start,
            day_end=preferences.day_end,
        )

    policy.validate()

    step = policy.step_minutes
    delta = timedelta(minutes=step)
    unit = step / 60

    max_run = (
        policy.max_continuous_minutes // step
    )

    days = sorted(hours_available)

    busy = list(busy)
    google_events = list(google_events or [])

    # ---------------------------------------------
    # STAGE 1: Globally optimal completion
    # ---------------------------------------------

    primary_start = perf_counter()

    primary = solve_flow(
        occurrences=occurrences,
        hours_available=hours_available,
        busy=busy,
        google_events=google_events,
        policy=policy,
        now=now,
        days_ahead=days_ahead,
    )

    primary_runtime = (
        perf_counter() - primary_start
    )

    original_assignments = _extract_assignments(
        primary.schedule.blocks,
        delta,
    )

    optimal_slots = len(original_assignments)

    # Preserve each task's completed workload.
    target = defaultdict(int)

    for k, t in original_assignments:
        target[k] += 1

    if optimal_slots == 0:
        return PersonalizedResult(
            schedule=primary.schedule,
            optimal=primary.optimal,
            status="NO_STUDY_REQUIRED_OR_FEASIBLE",
            quality_optimal=True,
            primary_slots=0,
            final_slots=0,
            original_cost=0,
            personalized_cost=0,
            primary_runtime=primary_runtime,
            secondary_runtime=0.0,
        )

    # ---------------------------------------------
    # STAGE 2: Construct full candidate time grid
    # ---------------------------------------------

    secondary_start = perf_counter()

    intervals = buffered_busy(
        busy,
        google_events,
        policy,
    )

    day_slots = {}
    free_slots = set()
    daily_budget = {}

    for day in days:

        daily_budget[day] = floor(
            hours_available[day] / unit + 1e-9
        )

        t = datetime.combine(
            day,
            policy.day_start,
        )

        end = datetime.combine(
            day,
            policy.day_end,
        )

        slots = []

        while t + delta <= end:

            slots.append(t)

            available = (
                t >= now
                and not any(
                    t < b and t + delta > a
                    for a, b in intervals
                )
            )

            if available:
                free_slots.add(t)

            t += delta

        day_slots[day] = slots

    slot_costs = build_slot_costs(
        sorted(free_slots),
        preferences,
        google_events,
    )

    # ---------------------------------------------
    # STAGE 3: CP-SAT decision variables
    # ---------------------------------------------

    model = cp_model.CpModel()

    x = {}

    by_slot = defaultdict(list)
    by_task = defaultdict(list)

    for k, occ in enumerate(occurrences):

        if target[k] == 0:
            continue

        earliest_day = (
            occ.due.date()
            - timedelta(days=days_ahead)
        )

        for t in sorted(free_slots):

            if t.date() < earliest_day:
                continue

            if t + delta > occ.due:
                continue

            var = model.NewBoolVar(
                f"x_{k}_{t:%Y%m%d_%H%M}"
            )

            x[k, t] = var

            by_slot[t].append(var)
            by_task[k].append(var)

    # Verify the primary solution is representable.
    if not original_assignments.issubset(x):
        raise RuntimeError(
            "Primary and secondary feasible regions "
            "are inconsistent"
        )

    # ---------------------------------------------
    # HARD CONSTRAINT 1: Preserve completion
    # ---------------------------------------------

    for k, count in target.items():
        model.Add(
            sum(by_task[k]) == count
        )

    model.Add(
        sum(x.values()) == optimal_slots
    )

    # ---------------------------------------------
    # HARD CONSTRAINT 2: No overlapping study
    # ---------------------------------------------

    occupied = {}

    for day, slots in day_slots.items():

        for t in slots:

            if not by_slot[t]:
                occupied[t] = 0
                continue

            var = model.NewBoolVar(
                f"occupied_{t:%Y%m%d_%H%M}"
            )

            model.Add(
                sum(by_slot[t]) == var
            )

            occupied[t] = var

    # ---------------------------------------------
    # HARD CONSTRAINT 3: Daily study budget
    # ---------------------------------------------

    daily_load = {}

    for day, slots in day_slots.items():

        cap = min(
            daily_budget[day],
            len(slots),
        )

        load = model.NewIntVar(
            0,
            cap,
            f"load_{day}",
        )

        model.Add(
            load == sum(
                occupied[t] for t in slots
            )
        )

        daily_load[day] = load

    # ---------------------------------------------
    # HARD CONSTRAINT 4: Mandatory breaks
    # ---------------------------------------------

    for day, slots in day_slots.items():

        for i in range(
            len(slots) - max_run
        ):

            window = slots[
                i:i + max_run + 1
            ]

            model.Add(
                sum(
                    occupied[t]
                    for t in window
                ) <= max_run
            )

    # ---------------------------------------------
    # SOFT OBJECTIVE 1: Preferred study times
    # ---------------------------------------------

    weights = preferences.weights

    objective = []

    for (k, t), var in x.items():

        objective.append(
            weights.time_preference
            * slot_costs[t]
            * var
        )

    # ---------------------------------------------
    # SOFT OBJECTIVE 2: Workload balancing
    # ---------------------------------------------

    if preferences.balance_workload:

        for day, load in daily_load.items():

            cap = min(
                daily_budget[day],
                len(day_slots[day]),
            )

            squared = model.NewIntVar(
                0,
                cap ** 2,
                f"squared_load_{day}",
            )

            model.AddMultiplicationEquality(
                squared,
                [load, load],
            )

            objective.append(
                weights.workload_balance
                * squared
            )

    # ---------------------------------------------
    # SOFT OBJECTIVE 3: Session fragmentation
    # ---------------------------------------------

    preferred_slots = max(
        1,
        (
            preferences.preferred_session_minutes
            + step - 1
        ) // step,
    )

    starts = {}

    for (k, t), var in x.items():

        previous = x.get(
            (k, t - delta),
            0,
        )

        start_var = model.NewBoolVar(
            f"start_{k}_{t:%Y%m%d_%H%M}"
        )

        # start = current AND NOT previous
        model.Add(start_var >= var - previous)
        model.Add(start_var <= var)
        model.Add(start_var <= 1 - previous)

        starts[k, t] = start_var

        objective.append(
            weights.fragmentation
            * preferred_slots
            * start_var
        )

        # Penalize sessions ending before the
        # preferred duration has been reached.
        for offset in range(1, preferred_slots):

            future = x.get(
                (k, t + offset * delta),
                0,
            )

            short = model.NewBoolVar(
                f"short_{k}_{t:%Y%m%d_%H%M}_{offset}"
            )

            model.Add(
                short >= start_var - future
            )

            model.Add(short <= start_var)
            model.Add(short <= 1 - future)

            objective.append(
                weights.fragmentation * short
            )

    # ---------------------------------------------
    # SOFT OBJECTIVE 4: Task switching
    # ---------------------------------------------

    for (k, t), start_var in starts.items():

        previous_occupied = occupied.get(
            t - delta,
            0,
        )

        switch = model.NewBoolVar(
            f"switch_{k}_{t:%Y%m%d_%H%M}"
        )

        model.Add(switch <= start_var)

        model.Add(
            switch <= previous_occupied
        )

        model.Add(
            switch >= (
                start_var
                + previous_occupied
                - 1
            )
        )

        objective.append(
            weights.course_switching * switch
        )

    # ---------------------------------------------
    # SOFT OBJECTIVE 5: Deadline safety
    # ---------------------------------------------

    # Discourage leaving preparation until the
    # deadline date, without making it illegal.

    for (k, t), var in x.items():

        if t.date() == occurrences[k].due.date():

            objective.append(
                weights.deadline_priority * var
            )

    model.Minimize(sum(objective))

    # ---------------------------------------------
    # Evaluate the original schedule
    # ---------------------------------------------

    def evaluate(assignments):

        cost = 0
        loads = defaultdict(int)

        occupied_times = {
            t for k, t in assignments
        }

        for k, t in assignments:

            loads[t.date()] += 1

            cost += (
                weights.time_preference
                * slot_costs[t]
            )

            if (
                t.date()
                == occurrences[k].due.date()
            ):
                cost += weights.deadline_priority

            if (k, t - delta) not in assignments:

                cost += (
                    weights.fragmentation
                    * preferred_slots
                )

                for offset in range(
                    1,
                    preferred_slots,
                ):

                    if (
                        k,
                        t + offset * delta,
                    ) not in assignments:

                        cost += weights.fragmentation

                if t - delta in occupied_times:

                    cost += weights.course_switching

        if preferences.balance_workload:

            cost += sum(
                weights.workload_balance
                * load ** 2
                for load in loads.values()
            )

        return cost

    original_cost = evaluate(
        original_assignments
    )

    # Never accept a worse objective value.
    model.Add(
        sum(objective) <= original_cost
    )

    # ---------------------------------------------
    # Warm start using the network-flow schedule
    # ---------------------------------------------

    for key, var in x.items():

        model.AddHint(
            var,
            int(key in original_assignments),
        )

    # ---------------------------------------------
    # STAGE 4: Optimize scheduling quality
    # ---------------------------------------------

    solver = cp_model.CpSolver()

    solver.parameters.max_time_in_seconds = (
        preferences.time_limit_seconds
    )

    solver.parameters.num_search_workers = 4

    status = solver.Solve(model)

    secondary_runtime = (
        perf_counter() - secondary_start
    )

    # Retain the original globally optimal schedule
    # if no usable personalized solution is found.

    if status not in (
        cp_model.OPTIMAL,
        cp_model.FEASIBLE,
    ):

        return PersonalizedResult(
            schedule=primary.schedule,
            optimal=primary.optimal,
            status=(
                "PRIMARY_FALLBACK_"
                + solver.StatusName(status)
            ),
            quality_optimal=False,
            primary_slots=optimal_slots,
            final_slots=optimal_slots,
            original_cost=original_cost,
            personalized_cost=original_cost,
            primary_runtime=primary_runtime,
            secondary_runtime=secondary_runtime,
        )

    assignments = {
        key
        for key, var in x.items()
        if solver.Value(var)
    }

    final_cost = evaluate(assignments)

    # ---------------------------------------------
    # STAGE 5: Validate the resulting schedule
    # ---------------------------------------------

    actual_counts = defaultdict(int)
    actual_loads = defaultdict(int)
    used_times = set()

    for k, t in assignments:

        if t in used_times:
            raise RuntimeError(
                "Overlapping study slots"
            )

        used_times.add(t)

        actual_counts[k] += 1
        actual_loads[t.date()] += 1

        if t not in free_slots:
            raise RuntimeError(
                "Study conflicts with calendar"
            )

        if t + delta > occurrences[k].due:
            raise RuntimeError(
                "Study scheduled after deadline"
            )

        if t.date() < (
            occurrences[k].due.date()
            - timedelta(days=days_ahead)
        ):
            raise RuntimeError(
                "Study scheduled too early"
            )

    if len(assignments) != optimal_slots:
        raise RuntimeError(
            "Primary optimality was lost"
        )

    if dict(actual_counts) != {
        k: n for k, n in target.items() if n
    }:
        raise RuntimeError(
            "Task completion counts changed"
        )

    for day, load in actual_loads.items():

        if load > daily_budget[day]:
            raise RuntimeError(
                "Daily study budget exceeded"
            )

    for day, slots in day_slots.items():

        streak = 0

        for t in slots:

            if t in used_times:
                streak += 1
            else:
                streak = 0

            if streak > max_run:
                raise RuntimeError(
                    "Mandatory break violated"
                )

    if final_cost > original_cost:
        raise RuntimeError(
            "Personalized schedule is worse"
        )

    # ---------------------------------------------
    # STAGE 6: Build final schedule
    # ---------------------------------------------

    blocks = _group_blocks(
        assignments,
        occurrences,
        delta,
    )

    daily_scheduled = {
        day: actual_loads[day] * unit
        for day in days
    }

    schedule = ScheduleResult(
        blocks=blocks,
        unplaced=dict(primary.schedule.unplaced),
        missed=dict(primary.schedule.missed),
        pending=dict(primary.schedule.pending),
        daily_scheduled=daily_scheduled,
    )

    return PersonalizedResult(
        schedule=schedule,
        optimal=primary.optimal,
        status=(
            "PERSONALIZED_"
            + solver.StatusName(status)
        ),
        quality_optimal=(
            status == cp_model.OPTIMAL
        ),
        primary_slots=optimal_slots,
        final_slots=len(assignments),
        original_cost=original_cost,
        personalized_cost=final_cost,
        primary_runtime=primary_runtime,
        secondary_runtime=secondary_runtime,
    )

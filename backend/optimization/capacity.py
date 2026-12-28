
"""Calculate available study capacity independently of optimization."""

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class CapacityResult:
    uncommitted_minutes: int
    break_adjusted_minutes: int
    remaining_allowance_minutes: int
    usable_minutes: int


def free_intervals(
    start: datetime,
    end: datetime,
    busy: list[tuple[datetime, datetime]],
) -> list[tuple[datetime, datetime]]:
    """Return uncommitted intervals within a given time range."""

    if end <= start:
        return []

    intervals = []
    cursor = start

    for busy_start, busy_end in sorted(busy):
        if busy_end <= busy_start:
            raise ValueError("Invalid busy interval")

        if busy_end <= cursor:
            continue

        if busy_start >= end:
            break

        if busy_start > cursor:
            intervals.append((cursor, busy_start))

        cursor = max(cursor, busy_end)

        if cursor >= end:
            break

    if cursor < end:
        intervals.append((cursor, end))

    return intervals


def study_minutes_in_interval(
    minutes: int,
    max_continuous: int = 90,
    break_minutes: int = 15,
) -> int:
    """Maximum study minutes in one uninterrupted free interval."""

    if minutes < 0:
        raise ValueError("Minutes cannot be negative")

    if max_continuous <= 0 or break_minutes < 0:
        raise ValueError("Invalid study or break duration")

    cycle = max_continuous + break_minutes

    full_cycles, remainder = divmod(minutes, cycle)

    return (
        full_cycles * max_continuous
        + min(remainder, max_continuous)
    )


def calculate_capacity(
    start: datetime,
    end: datetime,
    busy: list[tuple[datetime, datetime]],
    daily_limit_minutes: int,
    studied_minutes: int = 0,
    max_continuous: int = 90,
    break_minutes: int = 15,
) -> CapacityResult:
    """Calculate remaining study capacity within a time window."""

    if daily_limit_minutes < 0 or studied_minutes < 0:
        raise ValueError("Study minutes cannot be negative")

    if max_continuous <= 0 or break_minutes < 0:
        raise ValueError("Invalid study or break duration")

    # Short commitments still interrupt studying, but do not
    # necessarily provide enough time for a complete break.
    # Conservatively extend them to the minimum break length.
    adjusted_busy = [
        (a, max(b, a + timedelta(minutes=break_minutes)))
        for a, b in busy
        if b > a
    ]

    free = free_intervals(start, end, busy)
    adjusted_free = free_intervals(start, end, adjusted_busy)

    uncommitted = sum(
        int((b - a).total_seconds() // 60)
        for a, b in free
    )

    break_adjusted = sum(
        study_minutes_in_interval(
            int((b - a).total_seconds() // 60),
            max_continuous,
            break_minutes,
        )
        for a, b in adjusted_free
    )

    allowance = max(
        0,
        daily_limit_minutes - studied_minutes,
    )

    return CapacityResult(
        uncommitted_minutes=uncommitted,
        break_adjusted_minutes=break_adjusted,
        remaining_allowance_minutes=allowance,
        usable_minutes=min(break_adjusted, allowance),
    )

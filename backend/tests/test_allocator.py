
from datetime import date, datetime, timedelta

import pytest

from backend.optimization.allocator import (
    Assessment,
    DayAvailability,
    allocate_workload,
)


BASE_DATE = date(2026, 12, 28)


def dt(day_offset, hour, minute=0):
    day = BASE_DATE + timedelta(days=day_offset)

    return datetime(
        day.year,
        day.month,
        day.day,
        hour,
        minute,
    )


def make_day(
    offset,
    limit=360,
    studied=0,
    start_hour=9,
    end_hour=23,
    busy=(),
):
    return DayAvailability(
        date=BASE_DATE + timedelta(days=offset),
        start=dt(offset, start_hour),
        end=dt(offset, end_hour),
        daily_limit_minutes=limit,
        studied_minutes=studied,
        busy=tuple(busy),
    )


def allocated_on(result, offset):
    day = BASE_DATE + timedelta(days=offset)

    return sum(
        item.minutes
        for item in result.allocations
        if item.date == day
    )


def allocated_to(result, assessment_id):
    return sum(
        item.minutes
        for item in result.allocations
        if item.assessment_id == assessment_id
    )


def test_complete_feasible_workload():

    assessments = [
        Assessment(
            "math237",
            dt(2, 23),
            180,
        ),
        Assessment(
            "stat230",
            dt(2, 23),
            240,
        ),
    ]

    days = [
        make_day(0),
        make_day(1),
        make_day(2),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.status == "OPTIMAL"
    assert result.total_required_minutes == 420
    assert result.total_allocated_minutes == 420
    assert result.total_unallocated_minutes == 0
    assert result.shortfall == {}


def test_balanced_workload():

    assessments = [
        Assessment(
            "stat230",
            dt(1, 23),
            360,
        ),
    ]

    days = [
        make_day(0, limit=360),
        make_day(1, limit=360),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert allocated_on(result, 0) == 180
    assert allocated_on(result, 1) == 180
    assert result.peak_utilization == pytest.approx(0.5)


def test_balance_unequal_capacities():

    assessments = [
        Assessment(
            "stat230",
            dt(1, 23),
            360,
        ),
    ]

    days = [
        make_day(0, limit=240),
        make_day(1, limit=480),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert allocated_on(result, 0) == 120
    assert allocated_on(result, 1) == 240


def test_overloaded_workload():

    assessments = [
        Assessment(
            "math237",
            dt(0, 23),
            240,
        ),
        Assessment(
            "stat230",
            dt(0, 23),
            240,
        ),
    ]

    days = [
        make_day(0, limit=300),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.total_allocated_minutes == 300
    assert result.total_unallocated_minutes == 180
    assert sum(result.shortfall.values()) == 180


def test_earlier_deadline_priority():

    assessments = [
        Assessment(
            "urgent",
            dt(0, 12),
            120,
        ),
        Assessment(
            "later",
            dt(0, 23),
            120,
        ),
    ]

    days = [
        make_day(0, limit=120),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert allocated_to(result, "urgent") == 120
    assert allocated_to(result, "later") == 0
    assert result.shortfall == {"later": 120}


def test_morning_deadline():

    assessments = [
        Assessment(
            "morning_quiz",
            dt(0, 10),
            120,
        ),
    ]

    days = [
        make_day(0, limit=360),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.total_allocated_minutes == 60
    assert result.shortfall == {
        "morning_quiz": 60,
    }


def test_shared_deadline_capacity():

    assessments = [
        Assessment(
            "quiz1",
            dt(0, 10),
            60,
        ),
        Assessment(
            "quiz2",
            dt(0, 10),
            60,
        ),
    ]

    days = [
        make_day(0, limit=360),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.total_allocated_minutes == 60
    assert sum(result.shortfall.values()) == 60


def test_multiple_deadline_prefixes():

    assessments = [
        Assessment(
            "early",
            dt(0, 10),
            60,
        ),
        Assessment(
            "middle",
            dt(0, 11),
            60,
        ),
        Assessment(
            "late",
            dt(0, 23),
            60,
        ),
    ]

    days = [
        make_day(0, limit=360),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    # 9 AM to 11 AM provides 105 study minutes.
    assert allocated_to(result, "early") == 60
    assert allocated_to(result, "middle") == 45
    assert allocated_to(result, "late") == 60

    assert result.shortfall == {
        "middle": 15,
    }


def test_already_studied_today():

    assessments = [
        Assessment(
            "stat230",
            dt(0, 23),
            240,
        ),
    ]

    days = [
        make_day(
            0,
            limit=360,
            studied=180,
        ),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.daily_capacity[BASE_DATE] == 180
    assert result.total_allocated_minutes == 180
    assert result.total_unallocated_minutes == 60


def test_calendar_commitments():

    assessments = [
        Assessment(
            "math237",
            dt(0, 23),
            240,
        ),
    ]

    days = [
        make_day(
            0,
            limit=360,
            start_hour=15,
            busy=[
                (dt(0, 18), dt(0, 21)),
            ],
        ),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.daily_capacity[BASE_DATE] == 270
    assert result.total_allocated_minutes == 240


def test_past_deadline():

    assessments = [
        Assessment(
            "expired_quiz",
            dt(0, 8),
            120,
        ),
    ]

    days = [
        make_day(0),
        make_day(1),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.allocations == []
    assert result.shortfall == {
        "expired_quiz": 120,
    }


def test_pending_future_work():

    assessments = [
        Assessment(
            "future_exam",
            dt(10, 23),
            600,
        ),
    ]

    days = [
        make_day(0, limit=120),
        make_day(1, limit=120),
    ]

    result = allocate_workload(
        assessments,
        days,
    )

    assert result.total_allocated_minutes == 240
    assert result.shortfall == {}
    assert result.pending == {
        "future_exam": 360,
    }


def test_zero_remaining_work():

    assessments = [
        Assessment(
            "completed",
            dt(1, 23),
            0,
        ),
    ]

    result = allocate_workload(
        assessments,
        [make_day(0)],
    )

    assert result.allocations == []
    assert result.total_required_minutes == 0
    assert result.total_unallocated_minutes == 0


def test_no_available_capacity():

    assessments = [
        Assessment(
            "quiz",
            dt(0, 23),
            120,
        ),
    ]

    result = allocate_workload(
        assessments,
        [make_day(0, limit=0)],
    )

    assert result.allocations == []
    assert result.shortfall == {"quiz": 120}


def test_duplicate_assessment_ids():

    assessments = [
        Assessment("quiz", dt(1, 23), 60),
        Assessment("quiz", dt(1, 23), 90),
    ]

    with pytest.raises(ValueError):
        allocate_workload(
            assessments,
            [make_day(0)],
        )


def test_negative_remaining_work():

    assessments = [
        Assessment(
            "quiz",
            dt(1, 23),
            -60,
        ),
    ]

    with pytest.raises(ValueError):
        allocate_workload(
            assessments,
            [make_day(0)],
        )


def test_arbitrary_minute_accounting():

    assessments = [
        Assessment(
            "quiz",
            dt(1, 23),
            37,
        ),
    ]

    result = allocate_workload(
        assessments,
        [
            make_day(0),
            make_day(1),
        ],
    )

    assert result.total_allocated_minutes == 37
    assert result.total_unallocated_minutes == 0

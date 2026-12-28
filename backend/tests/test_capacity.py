
from datetime import datetime

from backend.optimization.capacity import (
    calculate_capacity,
    study_minutes_in_interval,
)


def dt(hour, minute=0):
    return datetime(2026, 12, 28, hour, minute)


def test_continuous_study():
    assert study_minutes_in_interval(90) == 90
    assert study_minutes_in_interval(105) == 90
    assert study_minutes_in_interval(120) == 105
    assert study_minutes_in_interval(240) == 210


def test_overlapping_commitments():
    result = calculate_capacity(
        start=dt(15),
        end=dt(23),
        busy=[
            (dt(18), dt(20)),
            (dt(19), dt(21)),
        ],
        daily_limit_minutes=600,
    )

    assert result.uncommitted_minutes == 300
    assert result.usable_minutes == 270


def test_remaining_daily_allowance():
    result = calculate_capacity(
        start=dt(15),
        end=dt(23),
        busy=[(dt(18), dt(20))],
        daily_limit_minutes=360,
        studied_minutes=90,
    )

    assert result.uncommitted_minutes == 360
    assert result.remaining_allowance_minutes == 270
    assert result.usable_minutes == 270


def test_daily_limit_reached():
    result = calculate_capacity(
        start=dt(15),
        end=dt(23),
        busy=[],
        daily_limit_minutes=240,
        studied_minutes=240,
    )

    assert result.usable_minutes == 0


def test_after_study_cutoff():
    result = calculate_capacity(
        start=dt(23),
        end=dt(22),
        busy=[],
        daily_limit_minutes=360,
    )

    assert result.usable_minutes == 0


def test_capacity_before_deadline():
    result = calculate_capacity(
        start=dt(9),
        end=dt(10),
        busy=[(dt(9, 30), dt(10))],
        daily_limit_minutes=360,
    )

    assert result.usable_minutes == 30


def test_short_commitment():
    result = calculate_capacity(
        start=dt(9),
        end=dt(12),
        busy=[(dt(10, 30), dt(10, 35))],
        daily_limit_minutes=360,
    )

    assert result.uncommitted_minutes == 175
    assert result.usable_minutes == 165

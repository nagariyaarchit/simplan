
from datetime import datetime, time, date

import pytest

from planner.preferences import (
    StudyPreferences,
    TimePreference,
    ObjectiveWeights,
    GymPreference,
    slot_preference_cost,
    build_slot_costs,
    get_gym_end_times,
    is_gym_event,
    daily_workload_cost,
    marginal_workload_cost,
)


@pytest.fixture
def prefs():
    return StudyPreferences()


@pytest.fixture
def gym_event():
    return {
        "summary": "Gym",
        "start": {
            "dateTime": "2026-12-28T17:00:00"
        },
        "end": {
            "dateTime": "2026-12-28T18:30:00"
        },
    }


# 1. Configuration validation

def test_default_preferences(prefs):
    prefs.validate()


def test_study_window(prefs):
    assert prefs.day_start == time(9, 0)
    assert prefs.day_end == time(23, 0)


def test_invalid_study_window():
    prefs = StudyPreferences(
        day_start=time(23, 0),
        day_end=time(9, 0),
    )

    with pytest.raises(ValueError):
        prefs.validate()


def test_negative_weight():
    weights = ObjectiveWeights(
        workload_balance=-1
    )

    with pytest.raises(ValueError):
        weights.validate()


def test_overlapping_preferences():
    prefs = StudyPreferences(
        time_preferences=(
            TimePreference(time(9), time(14), 8),
            TimePreference(time(12), time(17), 5),
        )
    )

    with pytest.raises(ValueError):
        prefs.validate()


# 2. Time-of-day preferences

@pytest.mark.parametrize(
    "hour,minute,expected",
    [
        (9, 0, 8),
        (11, 45, 8),
        (12, 0, 5),
        (16, 45, 5),
        (17, 0, 2),
        (18, 45, 2),
        (19, 0, 0),
        (22, 45, 0),
        (23, 0, 10),
    ],
)
def test_time_preferences(
    prefs, hour, minute, expected
):
    slot = datetime(
        2026, 12, 28, hour, minute
    )

    assert slot_preference_cost(
        slot, prefs
    ) == expected


def test_night_preferred_over_morning(prefs):
    morning = datetime(2026, 12, 28, 9)
    night = datetime(2026, 12, 28, 21)

    assert (
        slot_preference_cost(night, prefs)
        < slot_preference_cost(morning, prefs)
    )


# 3. Gym recognition

@pytest.mark.parametrize(
    "title,expected",
    [
        ("Gym", True),
        ("GYM", True),
        ("Evening Gym Session", True),
        ("Workout", True),
        ("Strength Training", True),
        ("MATH 237 Lecture", False),
        ("Gymnastics", False),
    ],
)
def test_gym_recognition(
    gym_event, title, expected
):
    gym_event["summary"] = title

    assert is_gym_event(gym_event) == expected


def test_cancelled_gym(gym_event):
    gym_event["status"] = "cancelled"

    assert not is_gym_event(gym_event)


def test_gym_disabled(gym_event):
    prefs = GymPreference(enabled=False)

    assert not is_gym_event(gym_event, prefs)


def test_gym_end_time(gym_event):
    result = get_gym_end_times([gym_event])

    assert result[date(2026, 12, 28)] == datetime(
        2026, 12, 28, 18, 30
    )


# 4. Post-gym preferences

def test_before_gym_penalty(prefs, gym_event):
    gym_times = get_gym_end_times([gym_event])

    slot = datetime(2026, 12, 28, 15)

    assert slot_preference_cost(
        slot, prefs, gym_times
    ) == 8


def test_gym_recovery(prefs, gym_event):
    gym_times = get_gym_end_times([gym_event])

    slot = datetime(2026, 12, 28, 18, 45)

    assert slot_preference_cost(
        slot, prefs, gym_times
    ) == 5


def test_after_gym_preference(prefs, gym_event):
    gym_times = get_gym_end_times([gym_event])

    slot = datetime(2026, 12, 28, 19)

    assert slot_preference_cost(
        slot, prefs, gym_times
    ) == 0


def test_no_gym_event(prefs):
    slot = datetime(2026, 12, 28, 15)

    assert slot_preference_cost(
        slot, prefs, {}
    ) == 5


def test_build_slot_costs(prefs, gym_event):
    slots = [
        datetime(2026, 12, 28, 9),
        datetime(2026, 12, 28, 15),
        datetime(2026, 12, 28, 19),
        datetime(2026, 12, 28, 22),
    ]

    costs = build_slot_costs(
        slots,
        prefs,
        [gym_event],
    )

    assert list(costs.values()) == [
        11, 8, 0, 0
    ]


# 5. Workload balancing

def test_daily_workload_cost():
    assert daily_workload_cost(0) == 0
    assert daily_workload_cost(4) == 16
    assert daily_workload_cost(8) == 64


def test_weighted_workload_cost():
    assert daily_workload_cost(4, weight=3) == 48


def test_marginal_cost():
    assert marginal_workload_cost(1) == 1
    assert marginal_workload_cost(2) == 3
    assert marginal_workload_cost(3) == 5
    assert marginal_workload_cost(4) == 7


def test_marginal_cost_identity():
    for n in range(1, 57):
        total = sum(
            marginal_workload_cost(k)
            for k in range(1, n + 1)
        )

        assert total == daily_workload_cost(n)


def test_balanced_workload_is_preferred():
    # Both schedules contain 25 hours of study.
    # Convert hours to 15-minute slots.

    unbalanced = [24, 24, 24, 24, 4]
    balanced = [20, 20, 20, 20, 20]

    unbalanced_cost = sum(
        daily_workload_cost(n)
        for n in unbalanced
    )

    balanced_cost = sum(
        daily_workload_cost(n)
        for n in balanced
    )

    assert sum(unbalanced) == sum(balanced)
    assert balanced_cost < unbalanced_cost


def test_invalid_workload():
    with pytest.raises(ValueError):
        daily_workload_cost(-1)


def test_invalid_marginal_slot():
    with pytest.raises(ValueError):
        marginal_workload_cost(0)

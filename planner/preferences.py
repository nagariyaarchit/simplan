
"""Personal study preferences for SimPlan.

Lower time-slot costs indicate more desirable study times.

Preferences are soft objectives. They must never reduce
the globally optimal completion count or violate hard
scheduling constraints.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
import re


@dataclass(frozen=True)
class TimePreference:
    """Preference cost for a particular time interval."""

    start: time
    end: time
    cost: int

    def validate(self):
        if self.start >= self.end:
            raise ValueError(
                "Preference start must precede end"
            )

        if self.cost < 0:
            raise ValueError(
                "Preference cost cannot be negative"
            )

    def contains(self, value: time) -> bool:
        return self.start <= value < self.end


@dataclass(frozen=True)
class ObjectiveWeights:
    """Relative importance of secondary objectives."""

    time_preference: int = 10
    workload_balance: int = 2
    fragmentation: int = 20
    course_switching: int = 15
    deadline_priority: int = 10

    def validate(self):
        for name, value in vars(self).items():
            if not isinstance(value, int) or value < 0:
                raise ValueError(
                    f"{name} must be a nonnegative integer"
                )


@dataclass(frozen=True)
class GymPreference:
    """Prefer studying after gym sessions."""

    enabled: bool = True

    keywords: tuple[str, ...] = (
        "gym",
        "workout",
        "weight training",
        "strength training",
    )

    recovery_minutes: int = 45

    # Preferred cost after gym and recovery.
    after_gym_cost: int = 0

    # Additional cost before gym or during recovery.
    before_gym_penalty: int = 5

    def validate(self):
        if self.recovery_minutes < 0:
            raise ValueError(
                "Recovery time cannot be negative"
            )

        if self.after_gym_cost < 0:
            raise ValueError(
                "After-gym cost cannot be negative"
            )

        if self.before_gym_penalty < 0:
            raise ValueError(
                "Before-gym penalty cannot be negative"
            )


def default_time_preferences():
    """Default profile for an evening-oriented student."""

    return (
        TimePreference(
            start=time(9, 0),
            end=time(12, 0),
            cost=8,
        ),
        TimePreference(
            start=time(12, 0),
            end=time(17, 0),
            cost=5,
        ),
        TimePreference(
            start=time(17, 0),
            end=time(19, 0),
            cost=2,
        ),
        TimePreference(
            start=time(19, 0),
            end=time(23, 0),
            cost=0,
        ),
    )


@dataclass(frozen=True)
class StudyPreferences:
    """Complete personal study preference configuration."""

    day_start: time = time(9, 0)
    day_end: time = time(23, 0)

    time_preferences: tuple[TimePreference, ...] = field(
        default_factory=default_time_preferences
    )

    weights: ObjectiveWeights = field(
        default_factory=ObjectiveWeights
    )

    gym: GymPreference = field(
        default_factory=GymPreference
    )

    # Sessions shorter than this are discouraged,
    # but remain legal when necessary.
    preferred_session_minutes: int = 90

    # Cost for times not covered by a preference interval.
    default_slot_cost: int = 10

    # Secondary optimization runtime.
    time_limit_seconds: float = 5.0

    # Enable workload balancing.
    balance_workload: bool = True

    def validate(self):
        if self.day_start >= self.day_end:
            raise ValueError(
                "Study window start must precede end"
            )

        if self.preferred_session_minutes <= 0:
            raise ValueError(
                "Preferred session length must be positive"
            )

        if self.default_slot_cost < 0:
            raise ValueError(
                "Default slot cost cannot be negative"
            )

        if self.time_limit_seconds <= 0:
            raise ValueError(
                "Optimization time limit must be positive"
            )

        self.weights.validate()
        self.gym.validate()

        intervals = sorted(
            self.time_preferences,
            key=lambda item: item.start,
        )

        for interval in intervals:
            interval.validate()

        for previous, current in zip(
            intervals, intervals[1:]
        ):
            if previous.end > current.start:
                raise ValueError(
                    "Time preference intervals overlap"
                )

    def base_slot_cost(self, start: datetime) -> int:
        """Return the base preference cost of a study slot."""

        for preference in self.time_preferences:
            if preference.contains(start.time()):
                return preference.cost

        return self.default_slot_cost


def _local_naive(value):
    """Convert Google Calendar timestamps to local time."""

    if "dateTime" in value:
        dt = datetime.fromisoformat(
            value["dateTime"].replace("Z", "+00:00")
        )

        if dt.tzinfo is not None:
            dt = dt.astimezone().replace(tzinfo=None)

        return dt

    if "date" in value:
        return datetime.combine(
            date.fromisoformat(value["date"]),
            time.min,
        )

    raise ValueError("Invalid calendar timestamp")


def _normalize(text):
    """Normalize event titles for keyword matching."""

    return " ".join(
        re.findall(r"[a-z0-9]+", text.lower())
    )


def is_gym_event(event, preferences=None):
    """Determine whether a Google event represents a gym session."""

    preferences = preferences or GymPreference()

    if not preferences.enabled:
        return False

    if event.get("status") == "cancelled":
        return False

    if "dateTime" not in event.get("start", {}):
        return False

    title = _normalize(
        event.get("summary", "")
    )

    for keyword in preferences.keywords:
        normalized = _normalize(keyword)

        if normalized and (
            f" {normalized} " in f" {title} "
        ):
            return True

    return False


def get_gym_end_times(
    google_events,
    preferences=None,
):
    """
    Return the latest gym finishing time for each day.

    Result:
        {
            date: datetime
        }
    """

    preferences = preferences or GymPreference()
    gym_end_times = {}

    for event in google_events or []:

        if not is_gym_event(event, preferences):
            continue

        try:
            start = _local_naive(event["start"])
            end = _local_naive(event["end"])

        except (KeyError, ValueError, TypeError):
            continue

        if end <= start:
            continue

        day = end.date()

        if (
            day not in gym_end_times
            or end > gym_end_times[day]
        ):
            gym_end_times[day] = end

    return gym_end_times


def slot_preference_cost(
    start,
    preferences,
    gym_end_times=None,
):
    """
    Calculate the personalized cost of a study slot.

    Lower cost = more desirable.

    Gym preferences are soft, not hard constraints.
    """

    cost = preferences.base_slot_cost(start)

    if not preferences.gym.enabled:
        return cost

    gym_end_times = gym_end_times or {}

    gym_end = gym_end_times.get(start.date())

    if gym_end is None:
        return cost

    preferred_start = gym_end + timedelta(
        minutes=preferences.gym.recovery_minutes
    )

    if start >= preferred_start:
        return min(
            cost,
            preferences.gym.after_gym_cost,
        )

    return (
        cost
        + preferences.gym.before_gym_penalty
    )


def build_slot_costs(
    slots,
    preferences=None,
    google_events=None,
):
    """
    Calculate preference costs for all candidate slots.

    Returns:
        {
            datetime: integer_cost
        }
    """

    preferences = preferences or StudyPreferences()
    preferences.validate()

    gym_end_times = get_gym_end_times(
        google_events,
        preferences.gym,
    )

    return {
        start: slot_preference_cost(
            start,
            preferences,
            gym_end_times,
        )
        for start in slots
    }


def daily_workload_cost(
    study_slots: int,
    weight: int = 1,
) -> int:
    """
    Convex workload penalty.

    Increasing daily study time becomes progressively
    more expensive, encouraging balanced workloads.
    """

    if study_slots < 0 or weight < 0:
        raise ValueError(
            "Study slots and weight must be nonnegative"
        )

    return weight * study_slots ** 2


def marginal_workload_cost(
    slot_number: int,
    weight: int = 1,
) -> int:
    """
    Additional cost of assigning the nth slot to a day.

    Derived from:

        n^2 - (n - 1)^2 = 2n - 1
    """

    if slot_number < 1:
        raise ValueError(
            "Slot number must be at least one"
        )

    if weight < 0:
        raise ValueError(
            "Weight cannot be negative"
        )

    return weight * (2 * slot_number - 1)


DEFAULT_PREFERENCES = StudyPreferences()

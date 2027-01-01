from datetime import datetime, timedelta, time

from sqlalchemy.orm import Session

from backend.config import APP_TIMEZONE
from backend.integrations.google_calendar import get_busy_events
from backend.optimization.allocator import DayAvailability
from backend.services.study_service import get_daily_study_minutes


async def build_day_availability(
    session: Session,
    horizon_days: int = 14,
    study_start: str = "09:00",
    study_end: str = "24:00",
    daily_limits: tuple[int, ...] = (
        240, 240, 240, 240, 240, 300, 300
    ),
    max_continuous_minutes: int = 90,
    break_minutes: int = 15,
) -> list[DayAvailability]:

    now = datetime.now(APP_TIMEZONE)
    local_now = now.replace(tzinfo=None)
    today = now.date()

    horizon_start = datetime.combine(today, time.min)

    horizon_end = datetime.combine(
        today + timedelta(days=horizon_days),
        time.min,
    )

    # Fetch calendar commitments once for the entire horizon.
    busy = await get_busy_events(
        horizon_start.replace(tzinfo=APP_TIMEZONE),
        horizon_end.replace(tzinfo=APP_TIMEZONE),
    )

    days = []

    for offset in range(horizon_days):
        current_date = today + timedelta(days=offset)

        start = datetime.combine(
            current_date,
            time.fromisoformat(study_start),
        )

        if study_end == "24:00":
            end = datetime.combine(
                current_date + timedelta(days=1),
                time.min,
            )
        else:
            end = datetime.combine(
                current_date,
                time.fromisoformat(study_end),
            )

        # Today: only consider time that has not elapsed.
        if offset == 0:
            start = min(max(start, local_now), end)

        day_busy = tuple(
            (busy_start, busy_end)
            for busy_start, busy_end in busy
            if busy_start < end and busy_end > start
        )

        studied_minutes = get_daily_study_minutes(
            session,
            current_date,
        )

        days.append(
            DayAvailability(
                date=current_date,
                start=start,
                end=end,
                daily_limit_minutes=daily_limits[
                    current_date.weekday()
                ],
                busy=day_busy,
                studied_minutes=studied_minutes,
                max_continuous_minutes=max_continuous_minutes,
                break_minutes=break_minutes,
            )
        )

    return days

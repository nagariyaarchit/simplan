
"""Study logging and academic progress management."""

from datetime import date, datetime

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from backend.config import APP_TIMEZONE

from backend.models import (
    Assessment,
    StudyLog,
)

from backend.services.assessment_service import (
    AssessmentNotFoundError,
)


def today_local() -> date:

    return datetime.now(APP_TIMEZONE).date()


def log_study(
    session: Session,
    assessment_id: str,
    minutes: int,
    study_date: date | None = None,
) -> StudyLog:

    if type(minutes) is not int or minutes <= 0:
        raise ValueError(
            "Study duration must be a positive integer"
        )

    if study_date is None:
        study_date = today_local()

    if type(study_date) is not date:
        raise ValueError("Invalid study date")

    if study_date > today_local():
        raise ValueError(
            "Cannot log study for a future date"
        )

    # Atomic database update prevents lost decrements
    # when two study requests update the same assessment.
    statement = (
        update(Assessment)
        .where(
            Assessment.id == assessment_id,
            Assessment.archived.is_(False),
        )
        .values(
            remaining_minutes=func.max(
                0,
                Assessment.remaining_minutes - minutes,
            )
        )
    )

    result = session.execute(statement)

    if result.rowcount != 1:
        raise AssessmentNotFoundError(
            f"Assessment not found: {assessment_id}"
        )

    log = StudyLog(
        assessment_id=assessment_id,
        study_date=study_date,
        minutes=minutes,
    )

    session.add(log)
    session.flush()

    return log


def get_daily_study_minutes(
    session: Session,
    study_date: date,
) -> int:

    statement = (
        select(
            func.coalesce(
                func.sum(StudyLog.minutes),
                0,
            )
        )
        .where(
            StudyLog.study_date == study_date
        )
    )

    return int(
        session.scalar(statement) or 0
    )


def get_assessment_study_minutes(
    session: Session,
    assessment_id: str,
    study_date: date | None = None,
) -> int:

    statement = (
        select(
            func.coalesce(
                func.sum(StudyLog.minutes),
                0,
            )
        )
        .where(
            StudyLog.assessment_id == assessment_id
        )
    )

    if study_date is not None:
        statement = statement.where(
            StudyLog.study_date == study_date
        )

    return int(
        session.scalar(statement) or 0
    )


def get_daily_study_breakdown(
    session: Session,
    study_date: date,
) -> dict[str, int]:

    statement = (
        select(
            StudyLog.assessment_id,
            func.sum(StudyLog.minutes),
        )
        .where(
            StudyLog.study_date == study_date
        )
        .group_by(
            StudyLog.assessment_id
        )
    )

    return {
        assessment_id: int(minutes)
        for assessment_id, minutes
        in session.execute(statement)
    }


def list_study_logs(
    session: Session,
    assessment_id: str | None = None,
    study_date: date | None = None,
) -> list[StudyLog]:

    statement = select(StudyLog)

    if assessment_id is not None:
        statement = statement.where(
            StudyLog.assessment_id == assessment_id
        )

    if study_date is not None:
        statement = statement.where(
            StudyLog.study_date == study_date
        )

    statement = statement.order_by(
        StudyLog.study_date.desc(),
        StudyLog.created_at.desc(),
    )

    return list(
        session.scalars(statement).all()
    )

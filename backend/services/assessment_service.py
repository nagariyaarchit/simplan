
"""Academic assessment management."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Course, Assessment


class AssessmentNotFoundError(LookupError):
    pass


def validate_minutes(minutes: int) -> None:

    if type(minutes) is not int or minutes < 0:
        raise ValueError(
            "Minutes must be a non-negative integer"
        )


def validate_deadline(deadline: datetime) -> None:

    if not isinstance(deadline, datetime):
        raise ValueError("Invalid deadline")

    if deadline.tzinfo is not None:
        raise ValueError(
            "Deadline must be a local naive datetime"
        )


def get_assessment(
    session: Session,
    assessment_id: str,
) -> Assessment:

    assessment = session.get(
        Assessment,
        assessment_id,
    )

    if assessment is None or assessment.archived:
        raise AssessmentNotFoundError(
            f"Assessment not found: {assessment_id}"
        )

    return assessment


def get_or_create_course(
    session: Session,
    code: str,
    name: str = "",
    color: str = "#818cf8",
) -> Course:

    code = code.strip().upper()

    if not code:
        raise ValueError("Course code cannot be empty")

    if len(code) > 30:
        raise ValueError("Course code is too long")

    course = session.scalar(
        select(Course).where(
            Course.code == code
        )
    )

    if course is not None:

        if course.archived:
            course.archived = False

        return course

    course = Course(
        code=code,
        name=name.strip(),
        color=color,
    )

    session.add(course)
    session.flush()

    return course


def create_assessment(
    session: Session,
    course_code: str,
    title: str,
    deadline: datetime,
    estimated_minutes: int,
    course_name: str = "",
    color: str = "#818cf8",
) -> Assessment:

    validate_minutes(estimated_minutes)
    validate_deadline(deadline)

    title = title.strip()

    if not title:
        raise ValueError("Assessment title cannot be empty")

    if len(title) > 200:
        raise ValueError("Assessment title is too long")

    course = get_or_create_course(
        session=session,
        code=course_code,
        name=course_name,
        color=color,
    )

    assessment = Assessment(
        course_id=course.id,
        title=title,
        deadline=deadline,
        estimated_minutes=estimated_minutes,
        remaining_minutes=estimated_minutes,
    )

    session.add(assessment)
    session.flush()

    return assessment


def list_assessments(
    session: Session,
    include_completed: bool = True,
) -> list[Assessment]:

    statement = (
        select(Assessment)
        .join(Course)
        .where(
            Assessment.archived.is_(False),
            Course.archived.is_(False),
        )
        .order_by(Assessment.deadline)
    )

    if not include_completed:
        statement = statement.where(
            Assessment.remaining_minutes > 0
        )

    return list(
        session.scalars(statement).all()
    )


def revise_remaining_work(
    session: Session,
    assessment_id: str,
    remaining_minutes: int,
) -> Assessment:

    validate_minutes(remaining_minutes)

    assessment = get_assessment(
        session,
        assessment_id,
    )

    assessment.remaining_minutes = remaining_minutes

    session.flush()

    return assessment


def change_deadline(
    session: Session,
    assessment_id: str,
    deadline: datetime,
) -> Assessment:

    validate_deadline(deadline)

    assessment = get_assessment(
        session,
        assessment_id,
    )

    assessment.deadline = deadline

    session.flush()

    return assessment


def complete_assessment(
    session: Session,
    assessment_id: str,
) -> Assessment:

    return revise_remaining_work(
        session=session,
        assessment_id=assessment_id,
        remaining_minutes=0,
    )


def archive_assessment(
    session: Session,
    assessment_id: str,
) -> Assessment:

    assessment = get_assessment(
        session,
        assessment_id,
    )

    assessment.archived = True

    session.flush()

    return assessment

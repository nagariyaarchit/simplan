
from datetime import date, datetime

import pytest

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import Base, create_database_engine

from backend.models import (
    Course,
    Assessment,
    StudyLog,
)


@pytest.fixture
def db(tmp_path):

    database_path = tmp_path / "test.db"

    engine = create_database_engine(
        f"sqlite:///{database_path}"
    )

    Base.metadata.create_all(engine)

    try:
        with Session(engine) as session:
            yield session

    finally:
        engine.dispose()


def create_assessment(db):

    course = Course(
        code="STAT 230",
        name="Probability",
    )

    db.add(course)
    db.flush()

    assessment = Assessment(
        course_id=course.id,
        title="Quiz preparation",
        deadline=datetime(2027, 1, 5, 12),
        estimated_minutes=120,
        remaining_minutes=120,
    )

    db.add(assessment)
    db.commit()

    return assessment


def test_create_course(db):

    course = Course(
        code="MATH 237",
        name="Calculus 3",
    )

    db.add(course)
    db.commit()

    saved = db.scalar(
        select(Course).where(
            Course.code == "MATH 237"
        )
    )

    assert saved is not None
    assert saved.name == "Calculus 3"


def test_duplicate_course_code(db):

    db.add(Course(code="STAT 230"))
    db.commit()

    db.add(Course(code="STAT 230"))

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_create_assessment(db):

    assessment = create_assessment(db)

    assert assessment.remaining_minutes == 120
    assert assessment.completed is False


def test_completion_is_derived(db):

    assessment = create_assessment(db)

    assessment.remaining_minutes = 0
    db.commit()

    assert assessment.completed is True


def test_increase_remaining_workload(db):

    assessment = create_assessment(db)

    assessment.remaining_minutes = 180
    db.commit()

    assert assessment.estimated_minutes == 120
    assert assessment.remaining_minutes == 180


def test_negative_remaining_workload(db):

    assessment = create_assessment(db)

    assessment.remaining_minutes = -10

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_store_study_log(db):

    assessment = create_assessment(db)

    log = StudyLog(
        assessment_id=assessment.id,
        study_date=date(2026, 12, 28),
        minutes=30,
    )

    db.add(log)
    db.commit()

    saved = db.scalar(select(StudyLog))

    assert saved.minutes == 30


def test_invalid_study_log(db):

    assessment = create_assessment(db)

    db.add(
        StudyLog(
            assessment_id=assessment.id,
            study_date=date(2026, 12, 28),
            minutes=0,
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_foreign_key_enforcement(db):

    db.add(
        StudyLog(
            assessment_id="nonexistent",
            study_date=date(2026, 12, 28),
            minutes=30,
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_archive_preserves_history(db):

    assessment = create_assessment(db)

    db.add(
        StudyLog(
            assessment_id=assessment.id,
            study_date=date(2026, 12, 28),
            minutes=60,
        )
    )

    assessment.archived = True

    db.commit()

    logs = db.scalars(select(StudyLog)).all()

    assert assessment.archived is True
    assert len(logs) == 1


def test_transaction_rollback(db):

    assessment = create_assessment(db)

    assessment.remaining_minutes = 90

    db.add(
        StudyLog(
            assessment_id=assessment.id,
            study_date=date(2026, 12, 28),
            minutes=-30,
        )
    )

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()

    assert assessment.remaining_minutes == 120


def test_persistence_across_sessions(db):

    assessment = create_assessment(db)

    assessment_id = assessment.id

    with Session(db.get_bind()) as another_session:

        saved = another_session.get(
            Assessment,
            assessment_id,
        )

        assert saved is not None
        assert saved.remaining_minutes == 120

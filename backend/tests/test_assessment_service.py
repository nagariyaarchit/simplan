
from datetime import datetime

import pytest

from sqlalchemy import select

from backend.models import Course

from backend.services.assessment_service import (
    AssessmentNotFoundError,
    create_assessment,
    get_assessment,
    list_assessments,
    revise_remaining_work,
    change_deadline,
    complete_assessment,
    archive_assessment,
)


def test_create_assessment(db, assessment):

    assert assessment.id is not None
    assert assessment.estimated_minutes == 120
    assert assessment.remaining_minutes == 120


def test_reuse_existing_course(db, assessment):

    second = create_assessment(
        session=db,
        course_code="stat 230",
        title="Assignment",
        deadline=datetime(2027, 1, 20, 23),
        estimated_minutes=180,
    )

    db.commit()

    courses = db.scalars(
        select(Course)
    ).all()

    assert len(courses) == 1
    assert second.course_id == assessment.course_id


def test_revise_remaining_work(db, assessment):

    revised = revise_remaining_work(
        db,
        assessment.id,
        240,
    )

    db.commit()

    assert revised.remaining_minutes == 240
    assert revised.estimated_minutes == 120


def test_negative_remaining_work(db, assessment):

    with pytest.raises(ValueError):

        revise_remaining_work(
            db,
            assessment.id,
            -30,
        )


def test_change_deadline(db, assessment):

    deadline = datetime(2027, 1, 22, 12)

    updated = change_deadline(
        db,
        assessment.id,
        deadline,
    )

    db.commit()

    assert updated.deadline == deadline


def test_complete_assessment(db, assessment):

    completed = complete_assessment(
        db,
        assessment.id,
    )

    db.commit()

    assert completed.completed is True
    assert completed.remaining_minutes == 0


def test_archive_assessment(db, assessment):

    archive_assessment(
        db,
        assessment.id,
    )

    db.commit()

    assert list_assessments(db) == []


def test_archived_assessment_not_accessible(
    db,
    assessment,
):

    archive_assessment(
        db,
        assessment.id,
    )

    db.commit()

    with pytest.raises(AssessmentNotFoundError):

        get_assessment(
            db,
            assessment.id,
        )


def test_list_incomplete_assessments(
    db,
    assessment,
):

    complete_assessment(
        db,
        assessment.id,
    )

    db.commit()

    assert len(list_assessments(db)) == 1

    assert list_assessments(
        db,
        include_completed=False,
    ) == []


def test_invalid_assessment_title(db):

    with pytest.raises(ValueError):

        create_assessment(
            session=db,
            course_code="STAT 230",
            title="   ",
            deadline=datetime(2027, 1, 15, 12),
            estimated_minutes=120,
        )

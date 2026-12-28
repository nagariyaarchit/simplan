
from datetime import datetime, timedelta

import pytest

from backend.services.assessment_service import (
    AssessmentNotFoundError,
    archive_assessment,
    create_assessment,
    revise_remaining_work,
)

from backend.services.study_service import (
    today_local,
    log_study,
    get_daily_study_minutes,
    get_assessment_study_minutes,
    get_daily_study_breakdown,
    list_study_logs,
)


def test_log_study(db, assessment):

    log = log_study(
        db,
        assessment.id,
        30,
    )

    db.commit()

    assert log.minutes == 30
    assert assessment.remaining_minutes == 90


def test_multiple_study_logs(db, assessment):

    log_study(db, assessment.id, 30)
    log_study(db, assessment.id, 45)

    db.commit()

    assert assessment.remaining_minutes == 45

    assert get_assessment_study_minutes(
        db,
        assessment.id,
    ) == 75


def test_study_beyond_remaining_work(
    db,
    assessment,
):

    log_study(
        db,
        assessment.id,
        180,
    )

    db.commit()

    assert assessment.remaining_minutes == 0

    assert get_assessment_study_minutes(
        db,
        assessment.id,
    ) == 180


def test_revised_workload_after_study(
    db,
    assessment,
):

    log_study(
        db,
        assessment.id,
        60,
    )

    revise_remaining_work(
        db,
        assessment.id,
        180,
    )

    db.commit()

    assert assessment.remaining_minutes == 180
    assert assessment.estimated_minutes == 120

    assert get_assessment_study_minutes(
        db,
        assessment.id,
    ) == 60


def test_daily_study_total(db, assessment):

    today = today_local()

    log_study(
        db,
        assessment.id,
        30,
        today,
    )

    log_study(
        db,
        assessment.id,
        45,
        today,
    )

    db.commit()

    assert get_daily_study_minutes(
        db,
        today,
    ) == 75


def test_daily_study_breakdown(db, assessment):

    second = create_assessment(
        session=db,
        course_code="MATH 237",
        title="Quiz",
        deadline=datetime(2027, 1, 20, 12),
        estimated_minutes=180,
    )

    today = today_local()

    log_study(db, assessment.id, 30, today)
    log_study(db, second.id, 60, today)

    db.commit()

    assert get_daily_study_breakdown(
        db,
        today,
    ) == {
        assessment.id: 30,
        second.id: 60,
    }


def test_study_history_by_date(db, assessment):

    today = today_local()
    yesterday = today - timedelta(days=1)

    log_study(
        db,
        assessment.id,
        30,
        yesterday,
    )

    log_study(
        db,
        assessment.id,
        60,
        today,
    )

    db.commit()

    assert get_daily_study_minutes(
        db,
        today,
    ) == 60

    assert get_daily_study_minutes(
        db,
        yesterday,
    ) == 30


@pytest.mark.parametrize(
    "minutes",
    [0, -30, 1.5, True],
)
def test_invalid_study_duration(
    db,
    assessment,
    minutes,
):

    with pytest.raises(ValueError):

        log_study(
            db,
            assessment.id,
            minutes,
        )


def test_future_study_date(db, assessment):

    tomorrow = today_local() + timedelta(days=1)

    with pytest.raises(ValueError):

        log_study(
            db,
            assessment.id,
            30,
            tomorrow,
        )


def test_archived_assessment(db, assessment):

    archive_assessment(
        db,
        assessment.id,
    )

    db.commit()

    with pytest.raises(AssessmentNotFoundError):

        log_study(
            db,
            assessment.id,
            30,
        )


def test_study_log_rollback(db, assessment):

    log_study(
        db,
        assessment.id,
        30,
    )

    db.rollback()

    assert assessment.remaining_minutes == 120

    assert get_assessment_study_minutes(
        db,
        assessment.id,
    ) == 0


def test_archive_preserves_study_logs(
    db,
    assessment,
):

    log_study(
        db,
        assessment.id,
        60,
    )

    archive_assessment(
        db,
        assessment.id,
    )

    db.commit()

    logs = list_study_logs(
        db,
        assessment_id=assessment.id,
    )

    assert len(logs) == 1
    assert logs[0].minutes == 60


def test_study_after_completion(db, assessment):

    revise_remaining_work(
        db,
        assessment.id,
        0,
    )

    log_study(
        db,
        assessment.id,
        30,
    )

    db.commit()

    assert assessment.remaining_minutes == 0

    assert get_assessment_study_minutes(
        db,
        assessment.id,
    ) == 30

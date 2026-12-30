
"""HTTP endpoints for study logging."""

from datetime import date, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import StudyLog

from backend.schemas import (
    StudyLogCreate,
    StudyLogResponse,
    StudyLogResult,
)

from backend.api.assessments import serialize_assessment

from backend.services.assessment_service import (
    AssessmentNotFoundError,
    get_assessment,
)

from backend.services.study_service import (
    log_study,
    list_study_logs,
)


router = APIRouter(
    prefix="/api/study-logs",
    tags=["Study Logs"],
)


def serialize_log(log: StudyLog) -> StudyLogResponse:

    return StudyLogResponse(
        id=log.id,
        assessmentId=log.assessment_id,
        studyDate=log.study_date,
        minutes=log.minutes,
        createdAt=log.created_at.replace(
            tzinfo=timezone.utc
        ),
    )


@router.post(
    "",
    response_model=StudyLogResult,
    status_code=201,
)
def create_study_log(
    payload: StudyLogCreate,
    db: Session = Depends(get_db),
):

    try:

        log = log_study(
            session=db,
            assessment_id=payload.assessmentId,
            minutes=payload.minutes,
            study_date=payload.studyDate,
        )

        assessment = get_assessment(
            db,
            payload.assessmentId,
        )

        response = StudyLogResult(
            log=serialize_log(log),
            assessment=serialize_assessment(
                db,
                assessment,
            ),
        )

        db.commit()

        return response

    except AssessmentNotFoundError as error:

        db.rollback()

        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error


@router.get(
    "",
    response_model=list[StudyLogResponse],
)
def get_study_logs(
    assessment_id: str | None = None,
    study_date: date | None = None,
    db: Session = Depends(get_db),
):

    logs = list_study_logs(
        session=db,
        assessment_id=assessment_id,
        study_date=study_date,
    )

    return [
        serialize_log(log)
        for log in logs
    ]

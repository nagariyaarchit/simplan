
"""HTTP endpoints for academic assessments."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from backend.config import APP_TIMEZONE
from backend.database import get_db
from backend.models import Assessment, Course

from backend.schemas import (
    AssessmentCreate,
    AssessmentUpdate,
    AssessmentResponse,
)

from backend.services.assessment_service import (
    AssessmentNotFoundError,
    create_assessment,
    get_assessment,
    list_assessments,
    revise_remaining_work,
    change_deadline,
    archive_assessment,
)


router = APIRouter(
    prefix="/api/assessments",
    tags=["Assessments"],
)


def normalize_deadline(value: datetime) -> datetime:

    if value.tzinfo is not None:
        value = value.astimezone(APP_TIMEZONE)

    return value.replace(tzinfo=None)


def serialize_assessment(
    session: Session,
    assessment: Assessment,
) -> AssessmentResponse:

    course = session.get(
        Course,
        assessment.course_id,
    )

    return AssessmentResponse(
        id=assessment.id,
        course=course.code,
        title=assessment.title,
        deadline=assessment.deadline.replace(
            tzinfo=APP_TIMEZONE
        ),
        estimatedMinutes=assessment.estimated_minutes,
        remainingMinutes=assessment.remaining_minutes,
        color=course.color,
        completed=assessment.completed,
    )


@router.get(
    "",
    response_model=list[AssessmentResponse],
)
def get_all_assessments(
    db: Session = Depends(get_db),
):

    assessments = list_assessments(db)

    return [
        serialize_assessment(db, assessment)
        for assessment in assessments
    ]


@router.post(
    "",
    response_model=AssessmentResponse,
    status_code=201,
)
def add_assessment(
    payload: AssessmentCreate,
    db: Session = Depends(get_db),
):

    try:

        assessment = create_assessment(
            session=db,
            course_code=payload.course,
            title=payload.title,
            deadline=normalize_deadline(
                payload.deadline
            ),
            estimated_minutes=payload.estimatedMinutes,
            color=payload.color,
        )

        response = serialize_assessment(
            db,
            assessment,
        )

        db.commit()

        return response

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error


@router.patch(
    "/{assessment_id}",
    response_model=AssessmentResponse,
)
def update_assessment(
    assessment_id: str,
    payload: AssessmentUpdate,
    db: Session = Depends(get_db),
):

    try:

        assessment = get_assessment(
            db,
            assessment_id,
        )

        if payload.completed is True:

            if payload.remainingMinutes not in (None, 0):
                raise ValueError(
                    "Completed preparation cannot have "
                    "positive remaining minutes"
                )

            revise_remaining_work(
                db,
                assessment_id,
                0,
            )

        elif payload.completed is False:

            if (
                payload.remainingMinutes is None
                or payload.remainingMinutes == 0
            ):
                raise ValueError(
                    "Reopening preparation requires "
                    "positive remaining minutes"
                )

            revise_remaining_work(
                db,
                assessment_id,
                payload.remainingMinutes,
            )

        elif payload.remainingMinutes is not None:

            revise_remaining_work(
                db,
                assessment_id,
                payload.remainingMinutes,
            )

        if payload.deadline is not None:

            change_deadline(
                db,
                assessment_id,
                normalize_deadline(payload.deadline),
            )

        response = serialize_assessment(
            db,
            assessment,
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


@router.delete(
    "/{assessment_id}",
    status_code=204,
)
def delete_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
):

    try:

        archive_assessment(
            db,
            assessment_id,
        )

        db.commit()

        return Response(status_code=204)

    except AssessmentNotFoundError as error:

        db.rollback()

        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

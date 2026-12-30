
"""API request and response schemas."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class AssessmentCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    course: str = Field(min_length=1, max_length=30)

    title: str = Field(min_length=1, max_length=200)

    deadline: datetime

    estimatedMinutes: int = Field(
        ge=0,
        strict=True,
    )

    color: str = Field(
        default="#818cf8",
        pattern=r"^#[0-9a-fA-F]{6}$",
    )


class AssessmentUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    remainingMinutes: int | None = Field(
        default=None,
        ge=0,
        strict=True,
    )

    deadline: datetime | None = None

    completed: bool | None = None


class AssessmentResponse(BaseModel):

    id: str
    course: str
    title: str
    deadline: datetime
    estimatedMinutes: int
    remainingMinutes: int
    color: str
    completed: bool


class StudyLogCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    assessmentId: str

    minutes: int = Field(
        gt=0,
        strict=True,
    )

    studyDate: date | None = None


class StudyLogResponse(BaseModel):

    id: str
    assessmentId: str
    studyDate: date
    minutes: int
    createdAt: datetime


class StudyLogResult(BaseModel):

    log: StudyLogResponse
    assessment: AssessmentResponse

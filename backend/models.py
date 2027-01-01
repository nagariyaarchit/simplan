
"""Persistent database models for SimPlan."""

from datetime import date, datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


def new_id() -> str:
    return str(uuid4())


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Course(Base):

    __tablename__ = "courses"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=new_id,
    )

    code: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        default="",
    )

    color: Mapped[str] = mapped_column(
        String(7),
        default="#818cf8",
    )

    archived: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )


class Assessment(Base):

    __tablename__ = "assessments"

    __table_args__ = (
        CheckConstraint("estimated_minutes >= 0"),
        CheckConstraint("remaining_minutes >= 0"),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=new_id,
    )

    course_id: Mapped[str] = mapped_column(
        ForeignKey("courses.id"),
        index=True,
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    deadline: Mapped[datetime] = mapped_column(
        DateTime,
        index=True,
        nullable=False,
    )

    estimated_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    remaining_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    archived: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
        onupdate=utc_now,
    )

    @property
    def completed(self) -> bool:
        return self.remaining_minutes == 0


class StudyLog(Base):

    __tablename__ = "study_logs"

    __table_args__ = (
        CheckConstraint("minutes > 0"),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=new_id,
    )

    assessment_id: Mapped[str] = mapped_column(
        ForeignKey("assessments.id"),
        index=True,
        nullable=False,
    )

    study_date: Mapped[date] = mapped_column(
        Date,
        index=True,
        nullable=False,
    )

    minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
    )

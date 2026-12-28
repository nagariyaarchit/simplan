
"""Shared backend test fixtures."""

from datetime import datetime

import pytest

from sqlalchemy.orm import Session

from backend.database import (
    Base,
    create_database_engine,
)

import backend.models

from backend.services.assessment_service import (
    create_assessment,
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


@pytest.fixture
def assessment(db):

    item = create_assessment(
        session=db,
        course_code="STAT 230",
        title="Midterm preparation",
        deadline=datetime(2027, 1, 15, 12),
        estimated_minutes=120,
    )

    db.commit()

    return item

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.planning_service import generate_plan


router = APIRouter(
    prefix="/api/plan",
    tags=["Planning"],
)

logger = logging.getLogger(__name__)


@router.post("/recalculate")
async def recalculate_plan(
    db: Session = Depends(get_db),
):
    try:
        return await generate_plan(db)

    except Exception:
        logger.exception("Failed to generate study plan")

        raise HTTPException(
            status_code=503,
            detail=(
                "Unable to generate study plan. "
                "Check calendar access and optimizer logs."
            ),
        )

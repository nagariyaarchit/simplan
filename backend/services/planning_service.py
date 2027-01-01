from sqlalchemy.orm import Session

from backend.services.assessment_service import list_assessments
from backend.services.calendar_service import build_day_availability

from backend.optimization.allocator import (
    Assessment as OptimizationAssessment,
    allocate_workload,
)


async def generate_plan(session: Session):

    # Retrieve unfinished assessments from SQLite.
    assessments = list_assessments(
        session,
        include_completed=False,
    )

    # Convert database models into optimizer inputs.
    workload = [
        OptimizationAssessment(
            id=assessment.id,
            deadline=assessment.deadline,
            remaining_minutes=assessment.remaining_minutes,
        )
        for assessment in assessments
    ]

    # Retrieve Google Calendar commitments and construct
    # availability for the next 14 days.
    days = await build_day_availability(session)

    # Run the existing mathematical optimizer.
    result = allocate_workload(workload, days)

    return {
        "status": result.status,

        "days": [
            {
                "date": day.date.isoformat(),

                "capacityMinutes":
                    result.daily_capacity[day.date],

                "allocations": [
                    {
                        "assessmentId": allocation.assessment_id,
                        "minutes": allocation.minutes,
                    }
                    for allocation in result.allocations
                    if allocation.date == day.date
                ],
            }
            for day in days
        ],

        "totalRequiredMinutes":
            result.total_required_minutes,

        "totalAllocatedMinutes":
            result.total_allocated_minutes,

        "totalUnallocatedMinutes":
            result.total_unallocated_minutes,

        "shortfall": result.shortfall,
        "pending": result.pending,
        "peakUtilization": result.peak_utilization,
    }

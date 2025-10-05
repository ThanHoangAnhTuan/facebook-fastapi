from fastapi import APIRouter

router = APIRouter(prefix="/analytics/events", tags=["analytics-events"])


@router.post("/track")
async def track_event():
    return {"message": "track event"}


@router.get("")
async def list_events():
    return {"message": "list events"}


@router.get("/funnel")
async def events_funnel():
    return {"message": "events funnel"}


@router.get("/cohort")
async def events_cohort():
    return {"message": "events cohort"}

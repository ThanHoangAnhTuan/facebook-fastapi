from fastapi import APIRouter

router = APIRouter(prefix="/media", tags=["cdn"])


@router.get("/{media_id}/cdn-url")
async def cdn_url(media_id: str):
    return {"message": f"cdn url for {media_id}"}


@router.post("/cdn/invalidate")
async def cdn_invalidate():
    return {"message": "cdn invalidate"}


@router.get("/cdn/stats")
async def cdn_stats():
    return {"message": "cdn stats"}

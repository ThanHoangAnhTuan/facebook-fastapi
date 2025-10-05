from fastapi import APIRouter

router = APIRouter(prefix="/media/storage", tags=["storage"])


@router.get("/usage")
async def storage_usage():
    return {"message": "storage usage"}


@router.get("/quota")
async def storage_quota():
    return {"message": "storage quota"}


@router.post("/cleanup")
async def storage_cleanup():
    return {"message": "storage cleanup"}

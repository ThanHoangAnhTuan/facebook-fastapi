from fastapi import APIRouter

router = APIRouter(prefix="/algorithms", tags=["algorithms"])


@router.get("")
async def list_algorithms():
    return {"message": "list algorithms"}


@router.put("/preference")
async def update_algorithm_preference():
    return {"message": "update algorithm preference"}


@router.get("/explanation")
async def algorithm_explanation():
    return {"message": "algorithm explanation"}

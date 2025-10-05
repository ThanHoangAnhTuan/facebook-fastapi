from fastapi import APIRouter

router = APIRouter(prefix="/search/filters", tags=["search-filters"])


@router.get("")
async def list_filters():
    return {"message": "list search filters"}


@router.post("")
async def create_filter():
    return {"message": "create search filter"}


@router.put("/{filter_id}")
async def update_filter(filter_id: str):
    return {"message": "update search filter", "filter_id": filter_id}


@router.delete("/{filter_id}")
async def delete_filter(filter_id: str):
    return {"message": "delete search filter", "filter_id": filter_id}

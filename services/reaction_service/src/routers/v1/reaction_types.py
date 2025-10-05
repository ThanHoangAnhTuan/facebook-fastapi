from fastapi import APIRouter

router = APIRouter(prefix="/reaction-types", tags=["Reaction Types"])


@router.get("")
async def list_reaction_types():
    return {"message": "list reaction types"}


@router.post("")
async def create_reaction_type():
    return {"message": "create reaction type"}


@router.put("/{type_id}")
async def update_reaction_type(type_id: str):
    return {"message": f"update reaction type {type_id}"}


@router.delete("/{type_id}")
async def delete_reaction_type(type_id: str):
    return {"message": f"delete reaction type {type_id}"}

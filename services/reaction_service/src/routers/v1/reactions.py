from fastapi import APIRouter

router = APIRouter(prefix="/reactions", tags=["Reactions"])


@router.post("")
async def add_reaction():
    return {"message": "add reaction"}


@router.delete("/{reaction_id}")
async def delete_reaction(reaction_id: str):
    return {"message": f"delete reaction {reaction_id}"}


@router.put("/{reaction_id}")
async def update_reaction(reaction_id: str):
    return {"message": f"update reaction {reaction_id}"}


@router.get("/{reaction_id}")
async def get_reaction(reaction_id: str):
    return {"message": f"get reaction {reaction_id}"}

from fastapi import APIRouter

router = APIRouter(prefix="/auth/sessions", tags=["sessions"])


@router.get("")
async def list_sessions():
    return {"sessions": []}


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    return {"message": "session deleted", "session_id": session_id}

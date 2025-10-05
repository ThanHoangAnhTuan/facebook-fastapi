from fastapi import APIRouter

router = APIRouter(prefix="/media/documents", tags=["documents"])


@router.post("/convert")
async def convert_document():
    return {"message": "convert document"}


@router.get("/{doc_id}/preview")
async def preview_document(doc_id: str):
    return {"message": f"preview document {doc_id}"}


@router.post("/extract-text")
async def extract_text():
    return {"message": "extract text"}

from fastapi import APIRouter, HTTPException, UploadFile
from pypdf.errors import PyPdfError
from backend.schemas import UploadResult
from backend.services.pdf_reader import extract_text
from backend.services.rag import add_document

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/upload_pdf", response_model=UploadResult)
def upload_pdf(file: UploadFile):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400, detail="Only PDF files are allowed.")

    data = file.file.read()
    try:
        text = extract_text(data)
    except PyPdfError:
        raise HTTPException(status_code=422, detail="Could not read this PDF.")

    if not text.strip():
        raise HTTPException(
            status_code=400, detail="The PDF is empty or has no extractable text."
        )

    count = add_document(text)
    return {"filename": file.filename, "chunks": count}

"""Document upload endpoint."""
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from app.services.docx_extractor import DocxExtractionError, extract_docx

router = APIRouter(prefix="/api", tags=["upload"])

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB (change if the team agrees on another limit)


@router.post("/upload")
def upload_document(file: UploadFile):
    name = file.filename or ""
    extension = Path(name).suffix.lower()
    if extension not in {".docx", ".txt"}:
        raise HTTPException(400, "Only TXT and DOCX files are allowed.")

    data = file.file.read(MAX_FILE_SIZE + 1)
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(413, "File is larger than 5 MB.")
    if not data:
        raise HTTPException(400, "File is empty.")

    if extension == ".txt":
        # Momina: call your TXT extractor here and return the same structure.
        raise HTTPException(501, "TXT extraction is not connected yet.")

    try:
        blocks = extract_docx(data)
    except DocxExtractionError as error:
        raise HTTPException(400, str(error))
    if not blocks:
        raise HTTPException(400, "No readable text found in the document.")

    return {
        "filename": name,
        "file_type": "docx",
        "blocks": blocks,
        "text": "\n".join(block["text"] for block in blocks),
    }

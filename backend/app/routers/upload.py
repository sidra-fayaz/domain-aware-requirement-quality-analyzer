
"""Document upload endpoint."""
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from database import SessionLocal
from models import Document, Requirement

from app.services.docx_extractor import DocxExtractionError, extract_docx
from app.services.txt_extractor import TxtExtractionError, extract_txt
from app.services.requirement_identifier import identify_requirements

router = APIRouter(prefix="/api", tags=["upload"])

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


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

    try:
        if extension == ".txt":
            blocks = extract_txt(data)
            file_type = "txt"
        else:
            blocks = extract_docx(data)
            file_type = "docx"

    except (DocxExtractionError, TxtExtractionError) as error:
        raise HTTPException(400, str(error))

    if not blocks:
        raise HTTPException(400, "No readable text found in the document.")

    requirements = identify_requirements(blocks)

    with SessionLocal.begin() as db:
        document = Document(
            filename=name,
            file_type=file_type
        )

        db.add(document)
        db.flush()
        
        for position, item in enumerate(requirements, start=1):
            requirement = Requirement(
                document_id=document.id,
                text=item["text"],
                position=position
            )
            db.add(requirement)
            db.flush()

            item["db_id"] = requirement.id

        document_id = document.id

    return {
        "document_id": document_id,
        "filename": name,
        "file_type": file_type,
        "blocks": blocks,
        "requirements": requirements,
        "text": "\n".join(block["text"] for block in blocks),
    }

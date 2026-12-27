from io import BytesIO

import pytest
from docx import Document

from app.services.docx_extractor import DocxExtractionError, extract_docx


def to_bytes(document):
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_paragraph_boundaries_and_blank_lines():
    doc = Document()
    doc.add_paragraph("The system shall   allow login.")
    doc.add_paragraph("")
    doc.add_paragraph("The system shall allow logout.")
    assert [b["text"] for b in extract_docx(to_bytes(doc))] == [
        "The system shall allow login.",
        "The system shall allow logout.",
    ]


def test_table_is_kept_in_document_order():
    doc = Document()
    doc.add_paragraph("Before")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "REQ-1"
    table.cell(0, 1).text = "The system shall save data."
    doc.add_paragraph("After")
    assert [b["text"] for b in extract_docx(to_bytes(doc))] == [
        "Before",
        "REQ-1 | The system shall save data.",
        "After",
    ]


def test_merged_cells_are_not_repeated():
    doc = Document()
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).merge(table.cell(0, 1)).text = "Heading"
    assert extract_docx(to_bytes(doc)) == [{"type": "table_row", "text": "Heading"}]


def test_invalid_file():
    with pytest.raises(DocxExtractionError):
        extract_docx(b"this is not a docx file")

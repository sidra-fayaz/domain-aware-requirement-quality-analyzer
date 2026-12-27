"""Extracts text from DOCX files, keeping paragraph and table order."""
from io import BytesIO

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


class DocxExtractionError(ValueError):
    """Raised when a file cannot be read as a DOCX document."""


def _clean(text: str) -> str:
    """Collapse tabs, line breaks and repeated spaces."""
    return " ".join(text.split())


def _walk(container):
    """Yield blocks from a document or table cell in reading order."""
    for item in container.iter_inner_content():
        if isinstance(item, Paragraph):
            text = _clean(item.text)
            if text:
                yield {"type": "paragraph", "text": text}
        elif isinstance(item, Table):
            yield from _walk_table(item)


def _walk_table(table: Table):
    seen = []  # a merged cell is returned more than once by python-docx
    for row in table.rows:
        cells = []
        for cell in row.cells:
            if cell._tc in seen:
                continue
            seen.append(cell._tc)
            text = " ".join(block["text"] for block in _walk(cell))
            if text:
                cells.append(text)
        if cells:
            yield {"type": "table_row", "text": " | ".join(cells)}


def extract_docx(data: bytes) -> list[dict]:
    """Return the text blocks of a DOCX file given as bytes."""
    try:
        document = Document(BytesIO(data))
        return list(_walk(document))
    except Exception as error:  # python-docx raises several unrelated types
        raise DocxExtractionError("The file is not a valid DOCX document.") from error

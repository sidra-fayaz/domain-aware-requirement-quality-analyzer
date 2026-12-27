"""Extracts and cleans text from TXT files."""


class TxtExtractionError(ValueError):
    """Raised when a TXT file cannot be decoded."""


def extract_txt(data: bytes) -> list[dict]:
    """
    Extract text from a TXT file provided as bytes.
    Return non-empty text blocks in the same format as DOCX extraction.
    """
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = data.decode("cp1252")
        except UnicodeDecodeError as error:
            raise TxtExtractionError(
                "The TXT file uses an unsupported text encoding."
            ) from error

    blocks = []

    for line in text.splitlines():
        cleaned_line = " ".join(line.split())

        if cleaned_line:
            blocks.append({
                "type": "paragraph",
                "text": cleaned_line
            })

    return blocks
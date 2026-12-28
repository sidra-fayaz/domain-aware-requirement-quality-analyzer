
"""Identifies individual requirements from extracted document text."""

import re


REQUIREMENT_ID_PATTERN = re.compile(
    r"^(?:FR|NFR|REQ)[-_ ]?\d+\b",
    re.IGNORECASE
)

REQUIREMENT_KEYWORD_PATTERN = re.compile(
    r"\b(?:shall|must|should|will)\b",
    re.IGNORECASE
)

# Split sentences at sentence-ending punctuation followed by a new sentence.
SENTENCE_SPLIT_PATTERN = re.compile(
    r"(?<=[.!?])\s+(?=[A-Z0-9])"
)


def identify_requirements(blocks: list[dict]) -> list[dict]:
    """
    Identify individual requirements from extracted document blocks.
    Each requirement sentence is kept as a separate requirement.
    """

    requirements = []

    for block in blocks:
        text = " ".join(block.get("text", "").split())

        if not text:
            continue

        # Handle requirement rows extracted from DOCX tables.
        cells = [cell.strip() for cell in text.split("|")]

        if len(cells) >= 2 and REQUIREMENT_ID_PATTERN.match(cells[0]):
            text = cells[1]

        # Split paragraphs containing multiple requirement sentences.
        sentences = SENTENCE_SPLIT_PATTERN.split(text)

        for sentence in sentences:
            sentence = " ".join(sentence.split())

            if not sentence:
                continue

            # Keep requirement statements, not ordinary document text.
            if (
                REQUIREMENT_ID_PATTERN.match(sentence)
                or REQUIREMENT_KEYWORD_PATTERN.search(sentence)
            ):
                requirements.append({
                    "requirement_id": f"REQ-{len(requirements) + 1:03d}",
                    "text": sentence
                })

    return requirements

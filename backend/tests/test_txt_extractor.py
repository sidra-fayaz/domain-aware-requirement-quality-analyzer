import pytest

from app.services.txt_extractor import extract_txt, TxtExtractionError


def test_extract_txt_utf8():
    data = "The system shall allow users to register.".encode("utf-8")

    blocks = extract_txt(data)

    assert len(blocks) == 1
    assert blocks[0]["text"] == "The system shall allow users to register."


def test_extract_txt_utf8_bom():
    data = "\ufeffThe system shall allow users to log in.".encode("utf-8")

    blocks = extract_txt(data)

    assert len(blocks) == 1
    assert blocks[0]["text"] == "The system shall allow users to log in."


def test_extract_txt_multiple_lines():
    data = (
        "The system shall allow registration.\n"
        "\n"
        "The system shall allow login."
    ).encode("utf-8")

    blocks = extract_txt(data)

    assert len(blocks) == 2


def test_extract_txt_empty_content():
    assert extract_txt(b"") == []


def test_extract_txt_cp1252():
    data = "The system shall display café.".encode("cp1252")

    blocks = extract_txt(data)

    assert blocks[0]["text"] == "The system shall display café."
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SAMPLES = Path(__file__).parent.parent / "sample_docs"


def upload(name, data):
    return client.post("/api/upload", files={"file": (name, data)})


def test_sample_documents():
    for path in SAMPLES.glob("*.docx"):
        response = upload(path.name, path.read_bytes())
        assert response.status_code == 200
        assert "shall" in response.json()["text"]


def test_wrong_type():
    assert upload("a.pdf", b"x").status_code == 400


def test_empty_file():
    assert upload("a.docx", b"").status_code == 400


def test_too_large():
    assert upload("a.docx", b"0" * (5 * 1024 * 1024 + 1)).status_code == 413


def test_corrupt_docx():
    assert upload("a.docx", b"broken").status_code == 400


import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.routers import analysis as analysis_router
from database import Base
from models import Document, Requirement, Finding


@pytest.fixture
def test_database(monkeypatch):
    # Create a separate temporary in-memory database for testing.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    # Make the analysis endpoint use the temporary database.
    monkeypatch.setattr(
        analysis_router, "SessionLocal", TestSessionLocal
    )

    # Create a document and a requirement for testing.
    with TestSessionLocal() as db:
        document = Document(
            filename="test_srs.txt",
            file_type="txt",
        )
        db.add(document)
        db.flush()

        requirement = Requirement(
            document_id=document.id,
            text="The system should process payments quickly and send a confirmation.",
            position=1,
        )
        db.add(requirement)
        db.commit()

        requirement_id = requirement.id

    yield TestSessionLocal, requirement_id

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_analysis_returns_findings_and_stores_them(test_database):
    TestSessionLocal, db_id = test_database
    client = TestClient(app)

    response = client.post(
        "/api/analyze/all",
        json=[
            {
                "db_id": db_id,
                "requirement_id": "REQ-001",
                "text": "The system should process payments quickly and send a confirmation.",
            }
        ],
    )

    assert response.status_code == 200

    findings = response.json()
    issue_types = {finding["issue_type"] for finding in findings}

    # Both detection modules should return findings.
    assert "atomicity" in issue_types
    assert "ambiguity" in issue_types

    # Verify that findings were actually saved in the database.
    with TestSessionLocal() as db:
        saved_findings = (
            db.query(Finding)
            .filter(Finding.requirement_id == db_id)
            .all()
        )

        saved_issue_types = {
            finding.issue_type for finding in saved_findings
        }

        assert "atomicity" in saved_issue_types
        assert "ambiguity" in saved_issue_types

        # Verify that findings are linked to the correct requirement.
        assert all(
            finding.requirement_id == db_id
            for finding in saved_findings
        )


def test_analysis_rejects_invalid_requirement_id(test_database):
    client = TestClient(app)

    response = client.post(
        "/api/analyze/all",
        json=[
            {
                "db_id": 999999,
                "requirement_id": "REQ-999",
                "text": "The system shall generate a receipt.",
            }
        ],
    )

    assert response.status_code == 404

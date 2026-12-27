import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.atomicity import check_atomicity


@pytest.mark.parametrize("text", [
    "The system shall save the record and email a report to the manager.",
    "The system shall validate and store the form.",
    "The system shall allow the user to upload a file and delete a file.",
    "The system shall encrypt the password, and it shall log the attempt.",
    "The system shall display the dashboard and send a notification.",
    "The system shall allow the admin to add, edit, and delete users.",
    "The system shall be able to search, filter and sort products.",
])
def test_non_atomic(text):
    assert check_atomicity("REQ-001", text)


@pytest.mark.parametrize("text", [
    "The system shall display the login page within 2 seconds.",
    "The system shall allow users to register.",
    "The system shall store the name and address of the customer.",
    "When the user logs in and opens the menu, the system shall display the profile.",
])
def test_atomic(text):
    assert check_atomicity("REQ-002", text) == []


def test_endpoint():
    response = TestClient(app).post("/api/analyze/atomicity", json=[
        {"requirement_id": "REQ-001", "text": "The system shall print and archive the invoice."},
        {"requirement_id": "REQ-002", "text": "The system shall print the invoice."},
    ])
    assert response.status_code == 200
    assert [f["requirement_id"] for f in response.json()] == ["REQ-001"]

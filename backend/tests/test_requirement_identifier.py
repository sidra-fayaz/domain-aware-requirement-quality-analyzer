from app.services.requirement_identifier import identify_requirements


def test_identifies_multiple_requirements_in_one_paragraph():
    blocks = [{
        "type": "paragraph",
        "text": (
            "The system shall allow users to register. "
            "The system shall allow users to log in. "
            "The system must store user details."
        )
    }]

    requirements = identify_requirements(blocks)

    assert len(requirements) == 3
    assert requirements[0]["requirement_id"] == "REQ-001"
    assert requirements[1]["requirement_id"] == "REQ-002"
    assert requirements[2]["requirement_id"] == "REQ-003"


def test_ignores_non_requirement_text():
    blocks = [{
        "type": "paragraph",
        "text": "This document describes the system overview."
    }]

    requirements = identify_requirements(blocks)

    assert requirements == []


from app.services.ambiguity import check_ambiguity


def test_detects_vague_term():
    findings = check_ambiguity(
        "REQ-001",
        "The system shall respond quickly."
    )

    assert any(
        finding["category"] == "vague_term"
        and finding["matched_text"].lower() == "quickly"
        for finding in findings
    )


def test_detects_vague_phrase():
    findings = check_ambiguity(
        "REQ-002",
        "The system shall process requests as soon as possible."
    )

    assert any(
        finding["category"] == "vague_phrase"
        for finding in findings
    )


def test_detects_weak_modal():
    findings = check_ambiguity(
        "REQ-003",
        "The system should allow users to update their profiles."
    )

    assert any(
        finding["category"] == "weak_modal"
        for finding in findings
    )


def test_does_not_flag_strong_modal():
    findings = check_ambiguity(
        "REQ-004",
        "The system shall authenticate registered users."
    )

    assert findings == []


def test_returns_no_findings_for_empty_text():
    assert check_ambiguity("REQ-005", "") == []

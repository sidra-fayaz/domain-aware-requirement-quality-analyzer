"""Combined atomicity and ambiguity analysis."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.atomicity import check_atomicity
from app.services.ambiguity import check_ambiguity
from database import SessionLocal
from models import Finding as FindingModel, Requirement as RequirementModel

router = APIRouter(prefix="/api/analyze", tags=["analysis"])


class RequirementInput(BaseModel):
    db_id: int
    requirement_id: str
    text: str


@router.post("/all")
def analyze_all(requirements: list[RequirementInput]):
    findings = []

    with SessionLocal.begin() as db:
        for requirement in requirements:

            if not db.get(RequirementModel, requirement.db_id):
                raise HTTPException(
                    status_code=404,
                    detail=f"Requirement {requirement.requirement_id} not found"
                )

            results = (
                check_atomicity(requirement.requirement_id, requirement.text)
                + check_ambiguity(requirement.requirement_id, requirement.text)
            )

            for finding in results:
                db.add(FindingModel(
                    requirement_id=requirement.db_id,
                    issue_type=finding["issue_type"],
                    category=finding.get("category"),
                    matched_text=finding.get("matched_text"),
                    explanation=finding["explanation"]
                ))

                findings.append(finding)

    return findings
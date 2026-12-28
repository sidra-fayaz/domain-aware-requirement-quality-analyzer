
"""API endpoint for ambiguity analysis."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.services.ambiguity import check_ambiguity


router = APIRouter(prefix="/api/analyze", tags=["analysis"])


class Requirement(BaseModel):
    requirement_id: str
    text: str


class Finding(BaseModel):
    requirement_id: str
    issue_type: str
    category: str
    matched_text: str
    explanation: str


@router.post("/ambiguity", response_model=list[Finding])
def analyze_ambiguity(requirements: list[Requirement]):
    return [
        finding
        for requirement in requirements
        for finding in check_ambiguity(
            requirement.requirement_id,
            requirement.text
        )
    ]

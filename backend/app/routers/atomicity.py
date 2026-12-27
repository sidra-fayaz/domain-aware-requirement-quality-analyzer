"""Atomicity analysis endpoint."""
from fastapi import APIRouter
from pydantic import BaseModel

from app.services.atomicity import check_atomicity

router = APIRouter(prefix="/api/analyze", tags=["analysis"])


class Requirement(BaseModel):
    requirement_id: str
    text: str


class Finding(BaseModel):
    requirement_id: str
    issue_type: str
    explanation: str


@router.post("/atomicity", response_model=list[Finding])
def analyze_atomicity(requirements: list[Requirement]):
    return [finding
            for r in requirements
            for finding in check_atomicity(r.requirement_id, r.text)]

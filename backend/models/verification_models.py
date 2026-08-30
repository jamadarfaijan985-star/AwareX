from pydantic import BaseModel
from typing import Optional


class ClaimRequest(BaseModel):
    claim_text: str
    language: str = "en"
    category: str = "general"
    submitted_by: Optional[str] = "anonymous"


class VerificationResult(BaseModel):
    claim_id: str
    claim_text: str
    language: str
    category: str
    status: str
    verification_score: int
    explanation: str
    evidence: list
    recommendation: str

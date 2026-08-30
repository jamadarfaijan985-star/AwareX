from fastapi import APIRouter

from models.verification_models import ClaimRequest
from services.verification_service import verify_claim
from services.source_service import check_live_sources

router = APIRouter()


@router.post("/claim")
def submit_claim(data: ClaimRequest):

    return verify_claim(
        claim_text=data.claim_text,
        language=data.language,
        category=data.category,
        submitted_by=data.submitted_by
    )


@router.post("/check-source")
def check_source(data: ClaimRequest):

    sources = check_live_sources(
        data.category
    )

    reachable = [
        source
        for source in sources
        if source["reachable"]
    ]

    return {
        "claim": data.claim_text,
        "category": data.category,
        "sources_checked": len(sources),
        "sources_reachable": len(reachable),
        "checked_at": (
            reachable[0]["checked_at"]
            if reachable
            else None
        ),
        "sources": sources
    }

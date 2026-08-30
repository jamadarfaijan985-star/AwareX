from fastapi import APIRouter

router = APIRouter()

@router.post("/match")
def match():
    return {
        "status": "potential_matches_found",
        "schemes": [
            {
                "name": "PMFME",
                "relevance": 0.85,
                "note": "Verify current official eligibility."
            }
        ]
    }

@router.get("/readiness")
def readiness():
    return {
        "readiness": 80,
        "missing_documents": ["Project Report / DPR"],
        "status": "INCOMPLETE"
    }

from fastapi import APIRouter

router = APIRouter()

@router.post("/innovation")
def innovation():
    return {
        "innovation_id": "IN001",
        "status": "created"
    }

@router.post("/readiness")
def readiness():
    return {
        "readiness": 75,
        "potential_ip_type": "Patent / Design - preliminary guidance",
        "missing_items": ["Technical drawings"],
        "disclaimer": "Formal IP decisions require review by the appropriate authority or professional."
    }

@router.get("/similar")
def similar():
    return {
        "results": [],
        "message": "Patent similarity search will be connected later."
    }

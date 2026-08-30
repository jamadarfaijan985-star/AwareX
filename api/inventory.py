from fastapi import APIRouter
from services.inventory_service import analyze_inventory

router = APIRouter()


@router.post("/analyze")
def analyze(data: dict):

    result = analyze_inventory(data)

    return {
        "module": "Inventory Intelligence",
        "status": "SUCCESS",
        **result
    }
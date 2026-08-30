from fastapi import APIRouter
from pydantic import BaseModel

from services.recovery_service import save_inventory

router = APIRouter()


class InventoryUpdate(BaseModel):
    product: str
    current_stock: float
    daily_usage: float


@router.post("/inventory")
def update_inventory(data: InventoryUpdate):
    return save_inventory(
        product=data.product,
        current_stock=data.current_stock,
        daily_usage=data.daily_usage
    )


@router.post("/forecast")
def forecast():
    return {
        "forecast_days": 7,
        "predicted_demand": 680,
        "current_inventory": 540,
        "status": "LOW",
        "recommendation": "Plan additional production or procurement."
    }

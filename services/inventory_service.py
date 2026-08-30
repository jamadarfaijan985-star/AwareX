from pathlib import Path
from datetime import datetime
import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "demand_forecasting_model.joblib"
)

_model_data = joblib.load(MODEL_PATH)
demand_model = _model_data["model"]


def analyze_inventory(data: dict):

    # --------------------------------------------------
    # Required input
    # --------------------------------------------------

    current_stock = float(data["current_stock"])
    reorder_point = float(data["reorder_point"])

    # --------------------------------------------------
    # Demand forecast input
    # --------------------------------------------------

    forecast_input = pd.DataFrame([{
        "region": data.get("region", "Maharashtra"),
        "sector": data.get("sector", "Food Processing"),
        "product": data.get("product", "Flour"),
        "day_of_week": int(data.get("day_of_week", 1)),
        "month": int(data.get("month", datetime.now().month)),
        "promotion": int(data.get("promotion", 0)),
        "unit_price": float(data.get("unit_price", 100)),
        "opening_stock": current_stock,
        "day_of_year": int(
            data.get(
                "day_of_year",
                datetime.now().timetuple().tm_yday
            )
        ),
        "week_of_year": int(
            data.get(
                "week_of_year",
                datetime.now().isocalendar().week
            )
        ),
    }])

    # --------------------------------------------------
    # Demand prediction
    # --------------------------------------------------

    predicted_demand = float(
        demand_model.predict(forecast_input)[0]
    )

    predicted_demand = max(0, predicted_demand)

    # --------------------------------------------------
    # Inventory risk
    # --------------------------------------------------

    projected_stock = current_stock - predicted_demand

    if current_stock <= reorder_point:
        risk = "HIGH"

    elif projected_stock <= 0:
        risk = "HIGH"

    elif projected_stock < reorder_point:
        risk = "MEDIUM"

    else:
        risk = "LOW"

    # --------------------------------------------------
    # Reorder recommendation
    # --------------------------------------------------

    target_stock = max(
        reorder_point,
        predicted_demand * 1.5
    )

    recommended_order = max(
        0,
        target_stock - current_stock
    )

    if risk == "HIGH":
        action = "REORDER_NOW"

    elif risk == "MEDIUM":
        action = "PLAN_REORDER"

    else:
        action = "NO_IMMEDIATE_ACTION"

    # --------------------------------------------------
    # Explanation
    # --------------------------------------------------

    explanation = (
        f"Current stock is {current_stock:.0f} units. "
        f"Forecast demand is {predicted_demand:.0f} units. "
        f"Reorder point is {reorder_point:.0f} units. "
        f"Inventory risk is {risk}."
    )

    return {
        "product": data.get("product", "Unknown"),
        "current_stock": round(current_stock, 2),
        "forecast_demand": round(predicted_demand, 2),
        "reorder_point": round(reorder_point, 2),
        "projected_stock": round(projected_stock, 2),
        "stockout_risk": risk,
        "recommended_order_quantity": round(
            recommended_order,
            2
        ),
        "action": action,
        "explanation": explanation,
    }
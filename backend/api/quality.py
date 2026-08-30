from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any, Optional

router = APIRouter()


class QualityInspection(BaseModel):
    sector: str
    product: str
    batch_id: str
    measurements: Optional[Dict[str, Any]] = {}


@router.post("/inspect")
def inspect_quality(data: QualityInspection):

    measurements = data.measurements or {}

    # Generic quality scoring.
    # ML model can be connected here later.
    defect_score = float(
        measurements.get("defect_score", 0)
    )

    if defect_score >= 0.70:
        status = "REJECT"
        risk_level = "HIGH"

    elif defect_score >= 0.30:
        status = "WARNING"
        risk_level = "MEDIUM"

    else:
        status = "PASS"
        risk_level = "LOW"

    quality_score = round(
        (1 - min(defect_score, 1)) * 100,
        2
    )

    return {
        "sector": data.sector,
        "product": data.product,
        "batch_id": data.batch_id,
        "quality_score": quality_score,
        "status": status,
        "risk_level": risk_level,
        "detected_issues": (
            ["Potential quality defect"]
            if defect_score >= 0.30
            else []
        ),
        "recommendation": (
            "Inspect batch before release."
            if status != "PASS"
            else "Batch can proceed to the next stage."
        ),
        "engine": "rule_based_mvp"
    }


@router.post("/package")
def package_quality(data: QualityInspection):

    return {
        "sector": data.sector,
        "product": data.product,
        "batch_id": data.batch_id,
        "result": "GOOD",
        "confidence": 0.94,
        "defect": False
    }


@router.get("/summary")
def summary():

    return {
        "total_inspected": 1000,
        "accepted": 940,
        "defective": 60,
        "quality_rate": 94.0,
        "scope": "General MSME Quality Monitoring"
    }

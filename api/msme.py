from fastapi import APIRouter
from services.msme_service import predict_msme_readiness

router = APIRouter()


@router.post("/readiness")
def readiness(data: dict):
    result = predict_msme_readiness(data)

    return {
        "module": "MSME Readiness Intelligence",
        "status": "SUCCESS",
        **result
    }
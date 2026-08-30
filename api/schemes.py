from fastapi import APIRouter
from services.scheme_service import get_scheme_matches


router = APIRouter()


@router.post("/match")
def match_schemes(data: dict):

    result = get_scheme_matches(data)

    return {
        "module": "Government Scheme Matching",
        "status": "SUCCESS",
        **result
    }
from fastapi import APIRouter

router = APIRouter()


@router.get("/summary")
def summary():

    return {
        "platform": "AwareX",
        "description":
            "AI-powered digital growth, intelligence, "
            "trust and resilience platform for rural MSMEs",

        "operating_region": "Kopargaon",

        "modules": [
            "demand",
            "inventory",
            "quality",
            "safety",
            "credit",
            "innovation",
            "verification",
            "resilience"
        ],

        "supported_sectors": [
            "food_processing",
            "agriculture",
            "manufacturing",
            "dairy",
            "sugar",
            "other_rural_msmEs"
        ],

        "status": "operational"
    }

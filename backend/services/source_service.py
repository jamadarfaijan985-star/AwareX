import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone


TRUSTED_SOURCES = [
    {
        "source_id": "SRC-MOFPI-PMFME",
        "name": "Ministry of Food Processing Industries",
        "organization": "Government of India",
        "url": "https://www.mofpi.gov.in/",
        "level": "OFFICIAL",
        "category": "government_scheme"
    },
    {
        "source_id": "SRC-PMFME-PORTAL",
        "name": "PMFME Official Portal",
        "organization": "Ministry of Food Processing Industries",
        "url": "https://pmfme.mofpi.gov.in/mis/",
        "level": "OFFICIAL",
        "category": "government_scheme"
    }
]


def get_trusted_sources(category=None):

    if category is None or category == "general":
        return TRUSTED_SOURCES

    return [
        source
        for source in TRUSTED_SOURCES
        if source["category"] == category
    ]


def fetch_source(source):

    try:

        response = requests.get(
            source["url"],
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0 AwareX-Verification/1.0"
            }
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Remove elements that don't contain useful evidence
        for element in soup([
            "script",
            "style",
            "noscript",
            "svg"
        ]):
            element.decompose()

        text = soup.get_text(
            " ",
            strip=True
        )

        return {
            **source,
            "reachable": True,
            "http_status": response.status_code,
            "content_length": len(text),

            # FULL extracted text for evidence analysis
            "content": text,

            # Short preview only for API display
            "content_preview": text[:2000],

            "checked_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

    except Exception as error:

        return {
            **source,
            "reachable": False,
            "http_status": None,
            "content_length": 0,
            "content": "",
            "content_preview": "",
            "error": str(error),
            "checked_at": datetime.now(
                timezone.utc
            ).isoformat()
        }


def check_live_sources(category):

    sources = get_trusted_sources(category)

    return [
        fetch_source(source)
        for source in sources
    ]

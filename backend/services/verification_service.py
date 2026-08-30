import re
import uuid
from datetime import datetime, timezone

from config.firebase import db
from recovery.journal import record_operation, mark_synced
from services.source_service import check_live_sources


NEGATIVE_TERMS = [
    "stopped",
    "cancelled",
    "cancelled",
    "closed",
    "banned",
    "discontinued",
    "withdrawn",
    "fraud",
    "fake"
]


def extract_relevant_evidence(claim_text, sources):

    claim_words = set(
        re.findall(
            r"[a-zA-Z]{3,}",
            claim_text.lower()
        )
    )

    stop_words = {
        "the",
        "has",
        "been",
        "this",
        "that",
        "and",
        "for",
        "with",
        "from",
        "was",
        "are"
    }

    claim_words -= stop_words

    evidence = []

    for source in sources:

        if not source.get("reachable"):
            continue

        content = source.get(
            "content",
            ""
        ).lower()

        matched_words = [
            word
            for word in claim_words
            if word in content
        ]

        if not matched_words:
            continue

        snippets = []

        for word in matched_words:

            position = content.find(word)

            if position == -1:
                continue

            start = max(
                0,
                position - 400
            )

            end = min(
                len(content),
                position + 1000
            )

            snippets.append(
                source["content"][start:end]
            )

        evidence.append({
            "source_id": source["source_id"],
            "source_name": source["name"],
            "organization": source["organization"],
            "source_level": source["level"],
            "url": source["url"],
            "matched_terms": matched_words,
            "evidence_snippets": snippets[:3],
            "checked_at": source["checked_at"]
        })

    return evidence


def determine_relationship(claim_text, evidence):

    if not evidence:

        return {
            "relationship": "INSUFFICIENT",
            "score": 20,
            "explanation":
                "No relevant evidence was found in the "
                "trusted sources checked."
        }

    claim_lower = claim_text.lower()

    negative_claim = any(
        term in claim_lower
        for term in NEGATIVE_TERMS
    )

    combined_evidence = " ".join(
        " ".join(item["evidence_snippets"])
        for item in evidence
    ).lower()

    # ------------------------------------------
    # Look for explicit evidence of stopping
    # ------------------------------------------

    stopping_evidence = any(
        term in combined_evidence
        for term in [
            "discontinued",
            "withdrawn",
            "terminated",
            "closed",
            "stopped",
            "cancelled"
        ]
    )

    # ------------------------------------------
    # Negative claim + no explicit cancellation
    # ------------------------------------------

    if negative_claim and not stopping_evidence:

        return {
            "relationship": "INSUFFICIENT",
            "score": 45,
            "explanation":
                "Relevant official information was found, "
                "but the retrieved evidence does not directly "
                "confirm that the claimed subsidy has been stopped."
        }

    # ------------------------------------------
    # Negative claim + explicit stopping language
    # ------------------------------------------

    if negative_claim and stopping_evidence:

        return {
            "relationship": "POTENTIALLY_SUPPORTED",
            "score": 80,
            "explanation":
                "The retrieved official evidence contains "
                "language related to discontinuation or withdrawal. "
                "The original official notification should be "
                "reviewed before treating the claim as confirmed."
        }

    # ------------------------------------------
    # General relevant evidence
    # ------------------------------------------

    return {
        "relationship": "SUPPORTED_EVIDENCE_FOUND",
        "score": 70,
        "explanation":
            "Relevant information was found in a trusted source. "
            "The evidence should be reviewed before treating "
            "the claim as verified."
    }


def verify_claim(
    claim_text,
    language,
    category,
    submitted_by
):

    claim_id = (
        "CLM-" +
        uuid.uuid4().hex[:8].upper()
    )

    # ------------------------------------------
    # LIVE SOURCES
    # ------------------------------------------

    sources = check_live_sources(
        category
    )

    # ------------------------------------------
    # EVIDENCE
    # ------------------------------------------

    evidence = extract_relevant_evidence(
        claim_text,
        sources
    )

    # ------------------------------------------
    # RELATIONSHIP
    # ------------------------------------------

    relationship = determine_relationship(
        claim_text,
        evidence
    )

    result = {

        "claim_id": claim_id,

        "claim_text": claim_text,

        "language": language,

        "category": category,

        "status":
            relationship["relationship"],

        "verification_score":
            relationship["score"],

        "explanation":
            relationship["explanation"],

        "evidence":
            evidence,

        "sources_checked":
            len(sources),

        "sources_reachable":
            len([
                s for s in sources
                if s.get("reachable")
            ]),

        "recommendation":
            "Do not forward this claim as verified. "
            "Review the cited official evidence first.",

        "submitted_by":
            submitted_by,

        "created_at":
            datetime.now(
                timezone.utc
            ).isoformat()
    }

    # ------------------------------------------
    # RECOVERY JOURNAL FIRST
    # ------------------------------------------

    record_operation(
        operation_id=claim_id,
        module="verification",
        action="claim_verification",
        collection="verification_claims",
        document_id=claim_id,
        payload=result
    )

    # ------------------------------------------
    # FIRESTORE
    # ------------------------------------------

    try:

        db.collection(
            "verification_claims"
        ).document(
            claim_id
        ).set(result)

        mark_synced(
            claim_id
        )

        result["storage_status"] = "SYNCED"

    except Exception as error:

        result["storage_status"] = (
            "RECOVERY_PENDING"
        )

        result["storage_error"] = str(
            error
        )

    return result

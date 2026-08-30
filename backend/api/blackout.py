from fastapi import APIRouter
import uuid

from config.firebase import db
from recovery.journal import record_operation, mark_synced, get_pending_operations

router = APIRouter()


DEMO_RECORDS = [
    {
        "id": "BATCH-001",
        "product": "Sugar",
        "stock": 5000,
        "quality": "GOOD"
    },
    {
        "id": "BATCH-002",
        "product": "Milk",
        "stock": 3200,
        "quality": "GOOD"
    },
    {
        "id": "BATCH-003",
        "product": "Sugar",
        "stock": 4100,
        "quality": "GOOD"
    }
]


@router.post("/prepare")
def prepare_blackout_demo():

    prepared = 0

    for record in DEMO_RECORDS:

        operation_id = f"BLACKOUT-{record['id']}"

        # Store the complete record in the recovery journal FIRST
        record_operation(
            operation_id=operation_id,
            module="blackout_demo",
            action="create",
            collection="blackout_demo",
            document_id=record["id"],
            payload=record
        )

        # Then write to Firestore
        db.collection("blackout_demo").document(
            record["id"]
        ).set(record)

        # Firestore successfully contains the record
        mark_synced(operation_id)

        prepared += 1

    return {
        "status": "prepared",
        "records_created": prepared,
        "recovery_backup": "READY"
    }


@router.post("/simulate")
def simulate_blackout():

    collection = db.collection("blackout_demo")

    deleted = 0

    for record in DEMO_RECORDS:

        record_id = record["id"]

        if collection.document(record_id).get().exists:
            collection.document(record_id).delete()
            deleted += 1

    return {
        "status": "blackout_simulated",
        "records_deleted": deleted,
        "system_state": "DATA_CORRUPTION_DETECTED"
    }


@router.get("/status")
def blackout_status():

    collection = db.collection("blackout_demo")

    missing = []
    available = 0

    for record in DEMO_RECORDS:

        record_id = record["id"]

        if collection.document(record_id).get().exists:
            available += 1
        else:
            missing.append(record_id)

    return {
        "expected_records": len(DEMO_RECORDS),
        "available_records": available,
        "missing_records": len(missing),
        "missing_ids": missing,
        "integrity": "OK" if not missing else "COMPROMISED"
    }


@router.get("/recovery-journal")
def recovery_journal_status():

    operations = get_pending_operations()

    blackout_operations = [
        operation
        for operation in operations
        if operation["module"] == "blackout_demo"
    ]

    return {
        "pending_operations": len(blackout_operations),
        "operations": blackout_operations
    }


@router.post("/recover")
def recover_blackout():

    collection = db.collection("blackout_demo")

    restored = []
    already_present = []

    for record in DEMO_RECORDS:

        record_id = record["id"]

        if collection.document(record_id).get().exists:
            already_present.append(record_id)
            continue

        operation_id = f"BLACKOUT-{record_id}"

        collection.document(record_id).set(record)

        mark_synced(operation_id)

        restored.append(record_id)

    return {
        "status": "recovery_completed",
        "restored_records": restored,
        "already_present": already_present,
        "restored_count": len(restored)
    }

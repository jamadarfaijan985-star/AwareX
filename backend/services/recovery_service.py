import uuid

from config.firebase import db
from recovery.journal import record_operation, mark_synced


def save_inventory(product, current_stock, daily_usage):
    operation_id = "OP-" + uuid.uuid4().hex[:8].upper()

    payload = {
        "product": product,
        "current_stock": current_stock,
        "daily_usage": daily_usage
    }

    # 1. Protect the operation locally FIRST
    record_operation(
        operation_id=operation_id,
        module="demand",
        action="inventory_update",
        collection="inventory",
        document_id=product,
        payload=payload
    )

    try:
        # 2. Write to Firestore
        db.collection("inventory").document(product).set({
            **payload,
            "operation_id": operation_id
        })

        # 3. Only mark synced after Firestore succeeds
        mark_synced(operation_id)

        return {
            "success": True,
            "operation_id": operation_id,
            "storage": "firestore",
            "recovery_status": "SYNCED"
        }

    except Exception as error:
        return {
            "success": False,
            "operation_id": operation_id,
            "storage": "local_recovery_journal",
            "recovery_status": "PENDING",
            "error": str(error)
        }

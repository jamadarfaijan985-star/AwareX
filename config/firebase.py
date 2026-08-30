from pathlib import Path

import firebase_admin
from firebase_admin import credentials, firestore

BASE_DIR = Path(__file__).resolve().parent.parent

SERVICE_ACCOUNT_PATH = (
    BASE_DIR / "awarex-partb-firebase-adminsdk-fbsvc-36f7557b37.json"
)

print(f"Firebase key path: {SERVICE_ACCOUNT_PATH}")
print(f"Firebase key exists: {SERVICE_ACCOUNT_PATH.exists()}")

if not firebase_admin._apps:
    cred = credentials.Certificate(str(SERVICE_ACCOUNT_PATH))
    firebase_admin.initialize_app(cred)

db = firestore.client()
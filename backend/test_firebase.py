from config.firebase import db

print("Firebase connection successful!")

doc_ref = db.collection("test").document("connection")

doc_ref.set({
    "project": "AwareX Part B",
    "status": "connected",
    "test": True
})

print("Firestore write successful!")
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "msme"
    / "msme_readiness_synthetic.csv"
)

MODEL_PATH = BASE_DIR / "models" / "credit_readiness_model.joblib"


# ============================================================
# LOAD DATA
# ============================================================

print("\nLoading MSME dataset for credit readiness...")

df = pd.read_csv(DATA_PATH)

print("Dataset:", df.shape)


# ============================================================
# CREDIT FEATURES
# ============================================================

features = [
    "employees",
    "annual_revenue_inr",
    "digital_adoption_pct",
    "formal_registration",
    "gst_registered",
    "udyam_registered",
    "fssai_registered",
    "banking_access",
    "bookkeeping",
    "loan_requirement",
]

# We derive a credit-readiness target from existing business
# formalization and financial-readiness indicators.
def credit_label(row):
    score = 0

    if row["formal_registration"]:
        score += 15

    if row["gst_registered"]:
        score += 15

    if row["udyam_registered"]:
        score += 15

    if row["banking_access"]:
        score += 15

    if row["bookkeeping"]:
        score += 15

    score += min(row["digital_adoption_pct"] * 0.10, 10)

    if row["annual_revenue_inr"] >= 500000:
        score += 5

    if row["employees"] >= 5:
        score += 5

    if row["loan_requirement"]:
        score += 5

    if score >= 70:
        return "CREDIT_READY"
    elif score >= 45:
        return "CREDIT_PREPARED"
    else:
        return "CREDIT_SUPPORT_NEEDED"


df["credit_label"] = df.apply(credit_label, axis=1)

X = df[features]
y = df["credit_label"]


# ============================================================
# TRAIN / TEST
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)


# ============================================================
# MODEL
# ============================================================

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1,
    max_depth=15,
)

print("\nTraining credit readiness model...")

model.fit(X_train, y_train)


# ============================================================
# EVALUATION
# ============================================================

pred = model.predict(X_test)

accuracy = accuracy_score(y_test, pred)

print("\n==========================================")
print(" CREDIT READINESS MODEL RESULTS")
print("==========================================")

print(f"Accuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, pred))


# ============================================================
# SAVE
# ============================================================

joblib.dump(
    {
        "model": model,
        "features": features,
        "target": "credit_label",
        "model_type": "RandomForestClassifier",
        "note": (
            "Credit readiness score is an analytical readiness "
            "assessment, not a prediction of loan approval."
        ),
    },
    MODEL_PATH,
)

print("\n==========================================")
print("MODEL SAVED")
print("==========================================")

print(MODEL_PATH)

print("==========================================\n")
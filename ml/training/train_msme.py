import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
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

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# LOAD DATA
# ============================================================

print("\nLoading MSME dataset...")
df = pd.read_csv(DATA_PATH)

print(f"Dataset shape: {df.shape}")
print("\nColumns:")
print(df.columns.tolist())


# ============================================================
# FEATURES / TARGET
# ============================================================

features = [
    "state",
    "district",
    "enterprise_type",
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

target = "readiness_label"

X = df[features]
y = df[target]


# ============================================================
# TRAIN / TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# ============================================================
# PREPROCESSING
# ============================================================

categorical_features = [
    "state",
    "district",
    "enterprise_type",
]

numeric_features = [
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


preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(
                handle_unknown="ignore",
                sparse_output=False
            ),
            categorical_features,
        ),
        (
            "numeric",
            "passthrough",
            numeric_features,
        ),
    ]
)


# ============================================================
# MODEL
# ============================================================

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1,
)


pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model),
    ]
)


# ============================================================
# TRAIN
# ============================================================

print("\nTraining MSME Readiness model...")

pipeline.fit(X_train, y_train)


# ============================================================
# EVALUATION
# ============================================================

predictions = pipeline.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\n==========================================")
print(" MSME READINESS MODEL RESULTS")
print("==========================================")

print(f"Accuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, predictions))


# ============================================================
# SAVE MODEL
# ============================================================

model_path = MODEL_DIR / "msme_readiness_model.joblib"

joblib.dump(
    {
        "model": pipeline,
        "features": features,
        "target": target,
        "model_type": "RandomForestClassifier",
    },
    model_path,
)


print("\n==========================================")
print("MODEL SAVED")
print("==========================================")
print(model_path)
print("==========================================\n")
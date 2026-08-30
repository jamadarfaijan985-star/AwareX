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
    / "quality"
    / "general_quality_synthetic.csv"
)

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# LOAD DATA
# ============================================================

print("\nLoading quality dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset shape: {df.shape}")


# ============================================================
# CLEAN DATA
# ============================================================

df = df.dropna()

print(f"After cleaning: {df.shape}")


# ============================================================
# FEATURES / TARGET
# ============================================================

features = [
    "product_category",
    "moisture_pct",
    "temperature_c",
    "ph",
    "density_g_ml",
    "color_index",
    "package_seal_pct",
    "contamination_index",
    "odor_score",
]

target = "quality_label"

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
    stratify=y,
)


# ============================================================
# PREPROCESSING
# ============================================================

categorical_features = [
    "product_category",
]

numeric_features = [
    "moisture_pct",
    "temperature_c",
    "ph",
    "density_g_ml",
    "color_index",
    "package_seal_pct",
    "contamination_index",
    "odor_score",
]


preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(
                handle_unknown="ignore",
                sparse_output=False,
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

print("\nTraining generalized quality model...")

pipeline.fit(X_train, y_train)


# ============================================================
# EVALUATION
# ============================================================

predictions = pipeline.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\n==========================================")
print(" GENERALIZED QUALITY MODEL RESULTS")
print("==========================================")

print(f"Accuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, predictions))


# ============================================================
# SAVE MODEL
# ============================================================

model_path = MODEL_DIR / "quality_model.joblib"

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
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "demand"
    / "daily_demand_synthetic.csv"
)

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# LOAD DATA
# ============================================================

print("\nLoading demand dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset shape: {df.shape}")


# ============================================================
# DATE FEATURES
# ============================================================

df["date"] = pd.to_datetime(df["date"])

df["day_of_year"] = df["date"].dt.dayofyear
df["week_of_year"] = df["date"].dt.isocalendar().week.astype(int)


# ============================================================
# FEATURES
# ============================================================

features = [
    "region",
    "sector",
    "product",
    "day_of_week",
    "month",
    "promotion",
    "unit_price",
    "opening_stock",
    "day_of_year",
    "week_of_year",
]

target = "demand_units"


df = df.dropna(subset=features + [target])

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
)


# ============================================================
# PREPROCESSING
# ============================================================

categorical_features = [
    "region",
    "sector",
    "product",
]

numeric_features = [
    "day_of_week",
    "month",
    "promotion",
    "unit_price",
    "opening_stock",
    "day_of_year",
    "week_of_year",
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

model = RandomForestRegressor(
    n_estimators=250,
    random_state=42,
    n_jobs=-1,
    max_depth=20,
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

print("\nTraining demand forecasting model...")

pipeline.fit(X_train, y_train)


# ============================================================
# EVALUATION
# ============================================================

predictions = pipeline.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = mean_squared_error(
    y_test,
    predictions
) ** 0.5
r2 = r2_score(y_test, predictions)


print("\n==========================================")
print(" DEMAND FORECASTING MODEL RESULTS")
print("==========================================")

print(f"MAE : {mae:.2f} units")
print(f"RMSE: {rmse:.2f} units")
print(f"R²  : {r2:.4f}")


# ============================================================
# SAVE MODEL
# ============================================================

model_path = MODEL_DIR / "demand_forecasting_model.joblib"

joblib.dump(
    {
        "model": pipeline,
        "features": features,
        "target": target,
        "model_type": "RandomForestRegressor",
    },
    model_path,
)


print("\n==========================================")
print("MODEL SAVED")
print("==========================================")

print(model_path)

print("==========================================\n")
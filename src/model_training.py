import os
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error

# =======================================
# PATHS
# =======================================
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))

data_path = os.path.join(project_root, "data", "StudentPerformanceFactors.csv")
model_path = os.path.join(project_root, "models", "grade_predictor.pkl")


# =======================================
# REAL COLUMN NAMES FROM YOUR DATASET
# =======================================
TARGET = "Exam_Score"

NUMERIC_FEATURES = [
    "Hours_Studied",
    "Attendance",
    "Sleep_Hours",
    "Previous_Scores",
    "Tutoring_Sessions",
    "Physical_Activity",
]

CATEGORICAL_FEATURES = [
    "Parental_Involvement",
    "Access_to_Resources",
    "Motivation_Level",
    "Internet_Access",
    "Teacher_Quality",
    "Peer_Influence",
    "Learning_Disabilities",
]


# =======================================
# LOAD + CLEAN DATA
# =======================================
def load_data():
    df = pd.read_csv(data_path)

    # Drop columns NOT in the selected feature list
    allowed = NUMERIC_FEATURES + CATEGORICAL_FEATURES + [TARGET]
    df = df[allowed]  # keep only required columns

    # Drop NaN rows
    df = df.dropna()

    return df


# =======================================
# TRAIN IMPROVED MODEL
# =======================================
def train_model():
    print("📘 Loading dataset...")
    df = load_data()
    print(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns.")

    X = df.drop(columns=[TARGET])
    y = df[TARGET]

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Preprocessor
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )

    # Tuned XGBoost model
    model = XGBRegressor(
        n_estimators=500,
        max_depth=6,
        learning_rate=0.03,
        subsample=0.9,
        colsample_bytree=0.8,
        reg_lambda=1.0,
        reg_alpha=0.2,
        min_child_weight=2,
        objective="reg:squarederror",
        random_state=42,
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    print("🚀 Training improved model...")
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    print(f"📊 Improved Model MAE: {mae:.3f}")

    # Save the model
    joblib.dump(pipeline, model_path)
    print(f"💾 Model saved to: {model_path}")

    # Also save prediction examples
    sample_output = os.path.join(project_root, "data", "prediction_samples.csv")
    pd.DataFrame({"actual": y_test, "predicted": predictions}).to_csv(sample_output, index=False)
    print(f"📁 Prediction samples saved to: {sample_output}")

    print("🎉 Training complete! Model can now predict realistic scores up to ~95.")


if __name__ == "__main__":
    train_model()

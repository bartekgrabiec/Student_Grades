import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer

def load_and_preprocess():

    # ----- Locate project root -----
    current_dir = os.path.dirname(os.path.abspath(__file__))      # /Project/src
    project_root = os.path.abspath(os.path.join(current_dir, ".."))  # /Project
    data_path = os.path.join(project_root, "data", "StudentPerformanceFactors.csv")

    print("Loading CSV from:", data_path)

    # ----- Load dataset -----
    df = pd.read_csv(data_path)

    # ----- Clean column names -----
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    if "exam_score" not in df.columns:
        raise ValueError("❌ ERROR: Dataset must contain 'exam_score' column!")

    # ----- Split features and target -----
    y = df["exam_score"]
    X = df.drop(columns=["exam_score"])

    # ----- Detect column types -----
    categorical_cols = X.select_dtypes(include=["object"]).columns.tolist()
    numeric_cols = X.select_dtypes(exclude=["object"]).columns.tolist()

    print("Categorical columns:", categorical_cols)
    print("Numeric columns:", numeric_cols)

    # ----- OneHotEncoder for binary/one-hot encoding -----
    encoder = OneHotEncoder(handle_unknown="ignore", drop="first")

    # Fit on ALL X (for saving encoded dataset)
    encoder.fit(X[categorical_cols])

    # Transform categorical → numeric
    encoded_array = encoder.transform(X[categorical_cols]).toarray()

    # Build encoded categorical column names
    encoded_col_names = encoder.get_feature_names_out(categorical_cols)

    # Build final encoded DataFrame
    encoded_df = pd.DataFrame(encoded_array, columns=encoded_col_names)

    # Add numeric columns back
    final_df = pd.concat([encoded_df, X[numeric_cols].reset_index(drop=True)], axis=1)

    # Add target column
    final_df["exam_score"] = y.values

    # ----- Save final encoded dataset -----
    encoded_data_path = os.path.join(project_root, "data", "encoded_student_data.csv")
    final_df.to_csv(encoded_data_path, index=False)

    print(f"💾 FULLY ENCODED DATA SAVED TO:\n{encoded_data_path}")

    # ----- Now prepare train/test split for ML -----
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", drop="first"), categorical_cols),
        ],
        remainder="passthrough"
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    return X_train, X_test, y_train, y_test, preprocessor

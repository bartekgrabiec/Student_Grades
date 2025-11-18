import os
import joblib
import pandas as pd

# Load model
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
model_path = os.path.join(project_root, "models", "grade_predictor.pkl")

print("Loading model from:", model_path)
model = joblib.load(model_path)

# Mapping UI → Dataset Column Names (only features used by the model)
COLUMN_MAP = {
    "hours_studied": "Hours_Studied",
    "attendance": "Attendance",
    "sleep_hours": "Sleep_Hours",
    "previous_scores": "Previous_Scores",
    "tutoring_sessions": "Tutoring_Sessions",
    "physical_activity": "Physical_Activity",

    "parental_involvement": "Parental_Involvement",
    "access_to_resources": "Access_to_Resources",
    "motivation_level": "Motivation_Level",
    "internet_access": "Internet_Access",
    "teacher_quality": "Teacher_Quality",
    "peer_influence": "Peer_Influence",
    "learning_disabilities": "Learning_Disabilities",
}


def predict_exam_score(input_data: dict) -> float:
    """
    Convert UI keys → model column names, ignore extra keys,
    prepare DataFrame and run prediction.
    """

    converted = {}

    for key, value in input_data.items():
        if key in COLUMN_MAP:
            converted[COLUMN_MAP[key]] = value
        else:
            # Ignore UI fields that the model does not use (e.g., gender)
            print(f"⚠️ Ignoring unused field: {key}")

    df = pd.DataFrame([converted])

    prediction = model.predict(df)[0]
    return float(prediction)


if __name__ == "__main__":
    sample = {
        "hours_studied": 5,
        "attendance": 90,
        "sleep_hours": 7,
        "previous_scores": 80,
        "tutoring_sessions": 1,
        "physical_activity": 2,
        "parental_involvement": "High",
        "access_to_resources": "Yes",
        "motivation_level": "High",
        "internet_access": "Yes",
        "teacher_quality": "Good",
        "peer_influence": "High",
        "learning_disabilities": "No",
        "gender": "Male",   # will be ignored
    }

    print("Predicted score:", predict_exam_score(sample))

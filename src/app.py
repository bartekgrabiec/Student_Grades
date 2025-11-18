from predict import predict_grade

def main():
    # Example input (UI will replace this)
    example_student = {
        "Hours Studied": 5,
        "Attendance": 90,
        "Extracurricular Activities": "Yes",
        "Sleep Hours": 7,
        "Previous Scores": 80,
        "Parental Support": "Medium",
        "Tutoring Sessions": 1,
        "Motivation Level": "High",
        "Class Participation": "High",
        "Internet Access": "Yes"
    }

    prediction = predict_grade(example_student)
    print("Predicted Performance Index:", prediction)

if __name__ == "__main__":
    main()

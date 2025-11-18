import sys
from typing import Dict

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QMainWindow,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QComboBox,
    QSpinBox,
    QDoubleSpinBox,
    QFrame,
    QMessageBox,
    QStackedWidget,
    QToolButton,
)

from predict import predict_exam_score


# =============================================================
# GLOBAL DARK THEME STYLESHEET
# =============================================================
DARK_STYLESHEET = """
QWidget {
    background-color: #1E1E1E;
    color: #E0E0E0;
    font-family: 'Arial';
    font-size: 15px;
}

QLabel {
    color: #E0E0E0;
}

QFrame#Card {
    background-color: #2B2B2B;
    border-radius: 12px;
    padding: 15px;
}

QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #3A3A3A;
    border-radius: 6px;
    padding: 6px;
    color: white;
    min-width: 220px;
}

QComboBox QAbstractItemView {
    background-color: #2E2E2E;
    color: white;
    selection-background-color: #2A9D8F;
    padding: 6px;
    min-width: 260px;
}

QPushButton {
    padding: 10px 16px;
    border-radius: 8px;
    border: none;
}

QPushButton#PrimaryButton {
    background-color: #2A9D8F;
    color: white;
}

QPushButton#PrimaryButton:hover {
    background-color: #23867C;
}

QPushButton#DangerButton {
    background-color: #D32F2F;
    color: white;
}

QPushButton#DangerButton:hover {
    background-color: #B71C1C;
}

QPushButton#SecondaryButton {
    background-color: #555555;
    color: white;
}

QPushButton#SecondaryButton:hover {
    background-color: #444444;
}
"""


# =============================================================
# HOME PAGE
# =============================================================
class HomePage(QWidget):
    start_prediction = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.build()

    def build(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(40)

        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Student Exam Score Predictor")
        title.setFont(QFont("Arial", 30, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("Predict student exam results using machine learning.")
        subtitle.setFont(QFont("Arial", 14))
        subtitle.setWordWrap(True)
        subtitle.setAlignment(Qt.AlignCenter)

        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)

        start_btn = QPushButton("Start Prediction")
        start_btn.setObjectName("PrimaryButton")
        start_btn.setFixedWidth(240)
        start_btn.clicked.connect(self.start_prediction.emit)

        layout.addWidget(card)
        layout.addWidget(start_btn, alignment=Qt.AlignCenter)

        self.setLayout(layout)


# =============================================================
# SECTION CARD (for grouping inputs)
# =============================================================
class SectionCard(QFrame):
    def __init__(self, title: str):
        super().__init__()
        self.setObjectName("Card")

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        header = QLabel(title)
        header.setFont(QFont("Arial", 18, QFont.Bold))
        header.setStyleSheet("color: #81D4FA;")

        layout.addWidget(header)

        self.inner = QFormLayout()
        self.inner.setSpacing(12)
        layout.addLayout(self.inner)

    def add_row(self, label, widget, tooltip=None):
        """Add a label + widget + optional tooltip icon."""
        row = QHBoxLayout()

        label_widget = QLabel(label)
        label_widget.setFont(QFont("Arial", 14))

        row.addWidget(label_widget)

        if tooltip:
            info_btn = QToolButton()
            info_btn.setIcon(QIcon.fromTheme("help-about"))
            info_btn.setStyleSheet("QToolButton { color: #81D4FA; }")
            info_btn.setToolTip(tooltip)
            row.addWidget(info_btn)

        row.addWidget(widget)
        self.inner.addRow(row)
# =============================================================
# INPUT FORM PAGE — Two Columns + Units + Tooltips
# =============================================================
class InputFormPage(QWidget):
    predict_requested = pyqtSignal(dict)
    back_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.numeric_inputs = {}
        self.dropdown_inputs = {}
        self.build()

    # ---------------------------
    # Helper creators
    # ---------------------------
    def _num_int(self, mn, mx, default):
        box = QSpinBox()
        box.setRange(mn, mx)
        box.setValue(default)
        return box

    def _num_double(self, mn, mx, step, default):
        box = QDoubleSpinBox()
        box.setDecimals(2)
        box.setRange(mn, mx)
        box.setSingleStep(step)
        box.setValue(default)
        return box

    def _style_dropdown(self, combo: QComboBox):
        combo.view().setMinimumWidth(260)

    # ---------------------------
    # Build UI
    # ---------------------------
    def build(self):

        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)

        # Header
        header = QLabel("Enter Student Information")
        header.setFont(QFont("Arial", 24, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("color: #4FC3F7;")

        main_layout.addWidget(header)

        # Two-column layout
        columns = QHBoxLayout()
        columns.setSpacing(20)

        # =============================================================
        # ACADEMIC FACTORS
        # =============================================================
        academic = SectionCard("Academic Factors")

        self.numeric_inputs["hours_studied"] = self._num_double(0, 24, 0.5, 2)
        academic.add_row(
            "Hours Studied (per day):",
            self.numeric_inputs["hours_studied"],
            tooltip="Average number of hours the student studies each day."
        )

        self.numeric_inputs["attendance"] = self._num_int(0, 100, 85)
        academic.add_row(
            "Attendance (%):",
            self.numeric_inputs["attendance"],
            tooltip="Percentage of total classes attended."
        )

        self.numeric_inputs["sleep_hours"] = self._num_double(0, 24, 0.5, 7)
        academic.add_row(
            "Sleep Hours (per night):",
            self.numeric_inputs["sleep_hours"],
            tooltip="Average number of hours the student sleeps each night."
        )

        self.numeric_inputs["previous_scores"] = self._num_double(0, 100, 0.5, 75)
        academic.add_row(
            "Previous Scores (0–100):",
            self.numeric_inputs["previous_scores"],
            tooltip="Average of previous exam and assignment scores."
        )

        self.numeric_inputs["tutoring_sessions"] = self._num_int(0, 50, 1)
        academic.add_row(
            "Tutoring Sessions (per week):",
            self.numeric_inputs["tutoring_sessions"],
            tooltip="Number of tutoring or extra learning sessions attended weekly."
        )

        self.numeric_inputs["physical_activity"] = self._num_double(0, 20, 0.5, 3)
        academic.add_row(
            "Physical Activity (hrs/week):",
            self.numeric_inputs["physical_activity"],
            tooltip="Weekly hours of exercise, sports or physical movement."
        )

        # =============================================================
        # PERSONAL FACTORS
        # =============================================================
        personal = SectionCard("Personal Factors")
        personal_opts = {
            "gender": ["Male", "Female"],
            "learning_disabilities": ["Yes", "No"],
            "motivation_level": ["Low", "Medium", "High"],
            "parental_involvement": ["Low", "Medium", "High"],
            "parental_education_level": ["Low", "Medium", "High"],
            "peer_influence": ["Low", "Medium", "High"],
        }

        personal_tooltips = {
            "gender": "Student's gender.",
            "learning_disabilities": "Whether the student has a diagnosed learning disability.",
            "motivation_level": "Student’s general study motivation level.",
            "parental_involvement": "How actively the parent participates in academic support.",
            "parental_education_level": "Highest education level achieved by parents.",
            "peer_influence": "How positively the student's peers support academic success.",
        }

        for key, options in personal_opts.items():
            combo = QComboBox()
            combo.addItems(options)
            self._style_dropdown(combo)
            self.dropdown_inputs[key] = combo

            personal.add_row(
                key.replace("_", " ").title() + ":",
                combo,
                tooltip=personal_tooltips[key]
            )

        # =============================================================
        # ENVIRONMENTAL FACTORS
        # =============================================================
        environment = SectionCard("Environmental Factors")
        environment_opts = {
            "access_to_resources": ["Yes", "No"],
            "extracurricular_activities": ["Yes", "No"],
            "internet_access": ["Yes", "No"],
            "family_income": ["Low", "Medium", "High"],
            "teacher_quality": ["Poor", "Average", "Good"],
            "school_type": ["Public", "Private"],
            "distance_from_home": ["Near", "Medium", "Far"],
        }

        environment_tooltips = {
            "access_to_resources": "Whether the student has access to books, materials, study tools.",
            "extracurricular_activities": "Whether the student participates in after-school activities.",
            "internet_access": "Whether the student has stable Internet at home.",
            "family_income": "General estimation of household income.",
            "teacher_quality": "Overall quality of the teacher(s).",
            "school_type": "Whether the school is public or private.",
            "distance_from_home": "How far the student lives from school.",
        }

        for key, options in environment_opts.items():
            combo = QComboBox()
            combo.addItems(options)
            self._style_dropdown(combo)
            self.dropdown_inputs[key] = combo

            environment.add_row(
                key.replace("_", " ").title() + ":",
                combo,
                tooltip=environment_tooltips[key],
            )

        # =============================================================
        # Add Sections to Left & Right Columns
        # =============================================================
        left = QVBoxLayout()
        left.addWidget(academic)
        left.addWidget(personal)
        left.addStretch()

        right = QVBoxLayout()
        right.addWidget(environment)
        right.addStretch()

        columns.addLayout(left)
        columns.addLayout(right)
        main_layout.addLayout(columns)

        # =============================================================
        # Bottom Buttons
        # =============================================================
        btns = QHBoxLayout()
        btns.setSpacing(20)

        predict_btn = QPushButton("Predict Exam Score")
        predict_btn.setObjectName("PrimaryButton")
        predict_btn.clicked.connect(self.submit)

        clear_btn = QPushButton("Clear")
        clear_btn.setObjectName("SecondaryButton")
        clear_btn.clicked.connect(self.clear_form)

        back_btn = QPushButton("Back")
        back_btn.setObjectName("DangerButton")
        back_btn.clicked.connect(self.back_requested.emit)

        btns.addStretch()
        btns.addWidget(predict_btn)
        btns.addWidget(clear_btn)
        btns.addWidget(back_btn)

        main_layout.addLayout(btns)
        main_layout.addStretch()

        self.setLayout(main_layout)

    # ---------------------------
    # Form Handling
    # ---------------------------
    def submit(self):
        data = self.collect()
        self.predict_requested.emit(data)

    def collect(self):
        data = {}
        for key, widget in self.numeric_inputs.items():
            data[key] = float(widget.value()) if isinstance(widget, QDoubleSpinBox) else int(widget.value())
        for key, combo in self.dropdown_inputs.items():
            data[key] = combo.currentText()
        return data

    def clear_form(self):
        for w in self.numeric_inputs.values():
            w.setValue(w.minimum())
        for c in self.dropdown_inputs.values():
            c.setCurrentIndex(0)


# =============================================================
# RESULT PAGE
# =============================================================
class ResultPage(QWidget):
    predict_again = pyqtSignal()
    exit_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.build()

    def build(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(30)

        title = QLabel("Predicted Exam Score")
        title.setFont(QFont("Arial", 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #4FC3F7;")

        self.score_label = QLabel("--")
        self.score_label.setFont(QFont("Arial", 50, QFont.Bold))
        self.score_label.setAlignment(Qt.AlignCenter)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFont(QFont("Arial", 18))
        self.status_label.setStyleSheet(
            "background-color:#333333; padding:12px; border-radius:10px;"
        )

        # Buttons
        btns = QHBoxLayout()
        btns.setSpacing(20)

        again = QPushButton("Predict Again")
        again.setObjectName("PrimaryButton")
        again.clicked.connect(self.predict_again.emit)

        exit_btn = QPushButton("Exit")
        exit_btn.setObjectName("DangerButton")
        exit_btn.clicked.connect(self.exit_requested.emit)

        btns.addWidget(again)
        btns.addWidget(exit_btn)

        layout.addWidget(title)
        layout.addWidget(self.score_label)
        layout.addWidget(self.status_label)
        layout.addLayout(btns)

        self.setLayout(layout)

    def update_result(self, score):
        self.score_label.setText(f"{score:.2f}")

        if score >= 75:
            color = "#2E7D32"
            msg = "Excellent Performance"
        elif score >= 50:
            color = "#FBC02D"
            msg = "Moderate Performance"
        else:
            color = "#C62828"
            msg = "Needs Improvement"

        self.status_label.setText(msg)
        self.status_label.setStyleSheet(
            f"background-color: {color}; color: white; padding:12px; border-radius:10px;"
        )


# =============================================================
# MAIN WINDOW
# =============================================================
class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Student Exam Score Predictor")
        self.setMinimumSize(1100, 750)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.home = HomePage()
        self.form = InputFormPage()
        self.result = ResultPage()

        self.stack.addWidget(self.home)
        self.stack.addWidget(self.form)
        self.stack.addWidget(self.result)

        self.home.start_prediction.connect(self.show_form)
        self.form.predict_requested.connect(self.process)
        self.form.back_requested.connect(self.show_home)
        self.result.predict_again.connect(self.show_form)
        self.result.exit_requested.connect(QApplication.instance().quit)

    def show_home(self):
        self.stack.setCurrentWidget(self.home)

    def show_form(self):
        self.stack.setCurrentWidget(self.form)

    def show_result(self):
        self.stack.setCurrentWidget(self.result)

    def process(self, data: Dict):
        try:
            score = predict_exam_score(data)
            self.result.update_result(score)
            self.show_result()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Prediction failed:\n{e}")


# =============================================================
# APP START
# =============================================================
def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLESHEET)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

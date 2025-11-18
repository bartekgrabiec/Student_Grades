import pandas as pd
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
data_path = os.path.join(project_root, "data", "StudentPerformanceFactors.csv")

df = pd.read_csv(data_path)
print("Columns in dataset:")
print(df.columns.tolist())
print("\nFirst few rows:")
print(df.head())

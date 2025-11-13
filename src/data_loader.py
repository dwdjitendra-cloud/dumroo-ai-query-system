import pandas as pd
import os


def load_student_data(path="data/students_data.csv"):
    """Load student data from CSV file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Data file not found at {path}")
    return pd.read_csv(path)

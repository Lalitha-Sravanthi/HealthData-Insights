
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

patients = pd.read_csv(RAW_DIR / "patients.csv")
encounters = pd.read_csv(RAW_DIR / "encounters.csv")


def explore_dataset(name, df):
    print("\n" + "=" * 60)
    print(f"DATASET: {name}")
    print("=" * 60)

    print(f"\nTotal rows: {df.shape[0]}")
    print(f"Total columns: {df.shape[1]}")

    print("\nCOLUMN NAMES:")
    print(df.columns.tolist())

    print("\nDATA TYPES:")
    print(df.dtypes.to_string())

    print("\nMISSING VALUES:")
    print(df.isnull().sum().to_string())

    print("\nDUPLICATE ROWS:")
    print(df.duplicated().sum())

    print("\nUNIQUE VALUES PER COLUMN:")
    print(df.nunique().to_string())


explore_dataset("PATIENTS", patients)
explore_dataset("ENCOUNTERS", encounters)

print("\n" + "=" * 60)
print("Dataset exploration completed successfully.")
print("=" * 60)

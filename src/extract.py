
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"


def extract_data():
    patients_path = RAW_DIR / "patients.csv"
    encounters_path = RAW_DIR / "encounters.csv"

    for path in [patients_path, encounters_path]:
        if not path.exists():
            raise FileNotFoundError(f"Missing file: {path}")

    patients = pd.read_csv(patients_path)
    encounters = pd.read_csv(encounters_path)

    print(f"Extracted patients: {len(patients)}")
    print(f"Extracted encounters: {len(encounters)}")

    return patients, encounters

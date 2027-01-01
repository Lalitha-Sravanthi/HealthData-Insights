
import time
import pandas as pd

from extract import extract_data
from transform import (
    clean_patients,
    clean_encounters,
    PROCESSED_DIR
)
from load import load_data


def run_pipeline():
    start_time = time.perf_counter()

    print("\n" + "=" * 60)
    print("HEALTHDATA INSIGHTS - ETL PIPELINE")
    print("=" * 60)

    # Stage 1: Extract
    print("\n[1/3] EXTRACT")

    patients_raw, encounters_raw = extract_data()

    # Stage 2: Transform
    print("\n[2/3] TRANSFORM")

    patients = clean_patients(patients_raw)

    encounters = clean_encounters(
        encounters_raw, patients
    )

    PROCESSED_DIR.mkdir(
        parents=True, exist_ok=True
    )

    patients.to_csv(
        PROCESSED_DIR / "patients_clean.csv",
        index=False
    )

    encounters.to_csv(
        PROCESSED_DIR / "encounters_clean.csv",
        index=False
    )

    quality_report = pd.DataFrame([
        {
            "dataset": name,
            "original_rows": original,
            "cleaned_rows": cleaned,
            "removed_rows": original - cleaned,
            "retention_percent": round(
                cleaned / original * 100, 2
            ) if original else 0
        }
        for name, original, cleaned in [
            (
                "patients",
                len(patients_raw),
                len(patients)
            ),
            (
                "encounters",
                len(encounters_raw),
                len(encounters)
            )
        ]
    ])

    quality_report.to_csv(
        PROCESSED_DIR / "data_quality_report.csv",
        index=False
    )

    print(quality_report.to_string(index=False))

    # Stage 3: Load
    print("\n[3/3] LOAD")

    load_data(
        patients,
        encounters,
        quality_report
    )

    elapsed = time.perf_counter() - start_time

    print("\n" + "=" * 60)
    print("ETL PIPELINE COMPLETED SUCCESSFULLY")
    print(f"Total records: {len(patients) + len(encounters)}")
    print(f"Execution time: {elapsed:.2f} seconds")
    print("=" * 60)


if __name__ == "__main__":
    run_pipeline()


from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def clean_patients(df):
    df = df.copy()
    df.columns = df.columns.str.lower().str.strip()

    # Retain only analytical columns
    columns = [
        "id",
        "birthdate",
        "deathdate",
        "gender",
        "race",
        "ethnicity",
        "city",
        "state",
        "healthcare_expenses",
        "healthcare_coverage",
        "income"
    ]

    df = df[columns].copy()
    df = df.rename(columns={"id": "patient_id"})

    # Remove exact duplicates
    df = df.drop_duplicates()

    # Standardize patient IDs
    df["patient_id"] = (
        df["patient_id"].astype("string").str.strip()
    )

    # Convert dates
    df["birthdate"] = pd.to_datetime(
        df["birthdate"], errors="coerce"
    )

    df["deathdate"] = pd.to_datetime(
        df["deathdate"], errors="coerce"
    )

    # Convert financial columns
    numeric_columns = [
        "healthcare_expenses",
        "healthcare_coverage",
        "income"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df[numeric_columns] = df[numeric_columns].replace(
        [np.inf, -np.inf], np.nan
    )

    # Validate required fields
    df = df.dropna(
        subset=["patient_id", "birthdate"] + numeric_columns
    )

    df = df[df["patient_id"] != ""]

    # Reject ambiguous duplicate IDs
    if df["patient_id"].duplicated().any():
        raise ValueError("Duplicate patient IDs detected.")

    # Validate financial values
    df = df[(df[numeric_columns] >= 0).all(axis=1)]

    # Validate recorded death dates
    df = df[
        df["deathdate"].isna()
        | (df["deathdate"] >= df["birthdate"])
    ]

    # Derived analytical field
    df["death_recorded"] = df["deathdate"].notna()

    return df.reset_index(drop=True)


def clean_encounters(df, patients):
    df = df.copy()
    df.columns = df.columns.str.lower().str.strip()

    columns = [
        "id",
        "start",
        "stop",
        "patient",
        "organization",
        "provider",
        "payer",
        "encounterclass",
        "code",
        "description",
        "base_encounter_cost",
        "total_claim_cost",
        "payer_coverage",
        "reasoncode",
        "reasondescription"
    ]

    df = df[columns].copy()

    df = df.rename(columns={
        "id": "encounter_id",
        "patient": "patient_id",
        "start": "start_time",
        "stop": "stop_time",
        "encounterclass": "encounter_class",
        "reasoncode": "reason_code",
        "reasondescription": "reason_description"
    })

    df = df.drop_duplicates()

    # Standardize identifiers
    for col in ["encounter_id", "patient_id"]:
        df[col] = df[col].astype("string").str.strip()

    # Convert timestamps
    for col in ["start_time", "stop_time"]:
        df[col] = pd.to_datetime(
            df[col],
            errors="coerce",
            utc=True
        )

    # Convert financial values
    numeric_columns = [
        "base_encounter_cost",
        "total_claim_cost",
        "payer_coverage"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df[numeric_columns] = df[numeric_columns].replace(
        [np.inf, -np.inf], np.nan
    )

    # Validate required fields
    df = df.dropna(subset=[
        "encounter_id",
        "patient_id",
        "start_time",
        "stop_time"
    ] + numeric_columns)

    df = df[
        (df["encounter_id"] != "")
        & (df["patient_id"] != "")
    ]

    if df["encounter_id"].duplicated().any():
        raise ValueError("Duplicate encounter IDs detected.")

    # Validate financial values
    df = df[(df[numeric_columns] >= 0).all(axis=1)]

    # Referential integrity
    df = df[
        df["patient_id"].isin(patients["patient_id"])
    ].copy()

    # Calculate encounter duration
    df["duration_minutes"] = (
        df["stop_time"] - df["start_time"]
    ).dt.total_seconds() / 60

    df = df[df["duration_minutes"] >= 0].copy()

    # Derived time fields
    df["encounter_year"] = df["start_time"].dt.year

    df["encounter_month"] = (
        df["start_time"].dt.strftime("%Y-%m")
    )

    # Claim amount not covered by payer
    df["uncovered_claim_amount"] = (
        df["total_claim_cost"] - df["payer_coverage"]
    )

    return df.reset_index(drop=True)


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    patients_raw = pd.read_csv(
        RAW_DIR / "patients.csv"
    )

    encounters_raw = pd.read_csv(
        RAW_DIR / "encounters.csv"
    )

    patients = clean_patients(patients_raw)

    encounters = clean_encounters(
        encounters_raw, patients
    )

    # Save cleaned datasets
    patients.to_csv(
        PROCESSED_DIR / "patients_clean.csv",
        index=False
    )

    encounters.to_csv(
        PROCESSED_DIR / "encounters_clean.csv",
        index=False
    )

    # Data quality report
    report = pd.DataFrame([
        {
            "dataset": "patients",
            "original_rows": len(patients_raw),
            "cleaned_rows": len(patients),
            "removed_rows": len(patients_raw) - len(patients),
            "retention_percent": round(
                len(patients) / len(patients_raw) * 100, 2
            )
        },
        {
            "dataset": "encounters",
            "original_rows": len(encounters_raw),
            "cleaned_rows": len(encounters),
            "removed_rows": len(encounters_raw) - len(encounters),
            "retention_percent": round(
                len(encounters) / len(encounters_raw) * 100, 2
            )
        }
    ])

    report.to_csv(
        PROCESSED_DIR / "data_quality_report.csv",
        index=False
    )

    print("\n" + "=" * 65)
    print("DATA TRANSFORMATION REPORT")
    print("=" * 65)

    print(report.to_string(index=False))

    print("\nMissing encounter reasons:",
          encounters["reason_description"].isna().sum())

    print("Unmatched patient IDs:",
          (~encounters["patient_id"].isin(
              patients["patient_id"]
          )).sum())

    print("Negative encounter durations:",
          (encounters["duration_minutes"] < 0).sum())

    print("Negative uncovered claim amounts:",
          (encounters["uncovered_claim_amount"] < 0).sum())

    print("\nProcessed files saved successfully.")
    print(PROCESSED_DIR)


if __name__ == "__main__":
    main()

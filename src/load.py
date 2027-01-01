
from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "healthcare.db"


def load_data(patients, encounters, quality_report):
    DB_DIR.mkdir(parents=True, exist_ok=True)

    # Work on a temporary database first
    temp_path = DB_DIR / "healthcare_temp.db"

    if temp_path.exists():
        temp_path.unlink()

    conn = sqlite3.connect(temp_path)

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        conn.executescript("""
        CREATE TABLE patients (
            patient_id TEXT PRIMARY KEY NOT NULL,
            birthdate TEXT NOT NULL,
            deathdate TEXT,
            gender TEXT,
            race TEXT,
            ethnicity TEXT,
            city TEXT,
            state TEXT,
            healthcare_expenses REAL,
            healthcare_coverage REAL,
            income REAL,
            death_recorded INTEGER
        );

        CREATE TABLE encounters (
            encounter_id TEXT PRIMARY KEY NOT NULL,
            start_time TEXT NOT NULL,
            stop_time TEXT NOT NULL,
            patient_id TEXT NOT NULL,
            organization TEXT,
            provider TEXT,
            payer TEXT,
            encounter_class TEXT,
            code INTEGER,
            description TEXT,
            base_encounter_cost REAL,
            total_claim_cost REAL,
            payer_coverage REAL,
            reason_code REAL,
            reason_description TEXT,
            duration_minutes REAL,
            encounter_year INTEGER,
            encounter_month TEXT,
            uncovered_claim_amount REAL,

            FOREIGN KEY (patient_id)
                REFERENCES patients(patient_id)
        );
        """)

        patients.to_sql(
            "patients", conn,
            if_exists="append", index=False
        )

        encounters.to_sql(
            "encounters", conn,
            if_exists="append", index=False
        )

        quality_report.to_sql(
            "data_quality", conn,
            if_exists="replace", index=False
        )

        # Create indexes for faster analytical queries
        conn.executescript("""
        CREATE INDEX idx_encounter_patient
        ON encounters(patient_id);

        CREATE INDEX idx_encounter_month
        ON encounters(encounter_month);

        CREATE INDEX idx_encounter_class
        ON encounters(encounter_class);
        """)

        # Verify database integrity
        violations = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            raise ValueError(
                "Foreign key violations detected."
            )

        patient_count = conn.execute(
            "SELECT COUNT(*) FROM patients"
        ).fetchone()[0]

        encounter_count = conn.execute(
            "SELECT COUNT(*) FROM encounters"
        ).fetchone()[0]

        if patient_count != len(patients):
            raise ValueError("Patient count mismatch.")

        if encounter_count != len(encounters):
            raise ValueError("Encounter count mismatch.")

        conn.commit()

        print(f"Loaded patients: {patient_count}")
        print(f"Loaded encounters: {encounter_count}")
        print("Foreign key validation: PASSED")
        print("Record count validation: PASSED")

    finally:
        conn.close()

    # Replace final database only after successful loading
    temp_path.replace(DB_PATH)

    print(f"Database saved: {DB_PATH}")

    return DB_PATH

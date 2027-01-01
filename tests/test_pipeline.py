
from pathlib import Path
import sys
import sqlite3
import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR / "src"))

from extract import extract_data
from transform import clean_patients, clean_encounters

DB_PATH = BASE_DIR / "database" / "healthcare.db"


@pytest.fixture(scope="module")
def datasets():
    patients_raw, encounters_raw = extract_data()

    patients = clean_patients(patients_raw)
    encounters = clean_encounters(
        encounters_raw, patients
    )

    return patients, encounters


@pytest.fixture(scope="module")
def db():
    assert DB_PATH.exists()

    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    yield conn

    conn.close()


# Test 1: Patient dataset extraction
def test_patient_extraction():
    patients, _ = extract_data()
    assert len(patients) == 121


# Test 2: Encounter dataset extraction
def test_encounter_extraction():
    _, encounters = extract_data()
    assert len(encounters) == 6558


# Test 3: Patient ID uniqueness
def test_unique_patient_ids(datasets):
    patients, _ = datasets
    assert patients["patient_id"].is_unique


# Test 4: Encounter ID uniqueness
def test_unique_encounter_ids(datasets):
    _, encounters = datasets
    assert encounters["encounter_id"].is_unique


# Test 5: Referential integrity
def test_patient_encounter_relationship(datasets):
    patients, encounters = datasets

    assert encounters["patient_id"].isin(
        patients["patient_id"]
    ).all()


# Test 6: Valid encounter durations
def test_encounter_duration(datasets):
    _, encounters = datasets

    assert (
        encounters["duration_minutes"] >= 0
    ).all()


# Test 7: Valid financial values
def test_financial_values(datasets):
    _, encounters = datasets

    columns = [
        "total_claim_cost",
        "payer_coverage",
        "base_encounter_cost"
    ]

    assert (
        encounters[columns] >= 0
    ).all().all()


# Test 8: Claim coverage calculation
def test_uncovered_claim_calculation(datasets):
    _, encounters = datasets

    expected = (
        encounters["total_claim_cost"]
        - encounters["payer_coverage"]
    )

    pd.testing.assert_series_equal(
        encounters["uncovered_claim_amount"],
        expected,
        check_names=False
    )


# Test 9: Database existence
def test_database_exists():
    assert DB_PATH.exists()
    assert DB_PATH.stat().st_size > 0


# Test 10: Database record counts
def test_database_record_counts(db, datasets):
    patients, encounters = datasets

    patient_count = db.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    encounter_count = db.execute(
        "SELECT COUNT(*) FROM encounters"
    ).fetchone()[0]

    assert patient_count == len(patients)
    assert encounter_count == len(encounters)


# Test 11: Database foreign keys
def test_database_foreign_keys(db):
    violations = db.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    assert violations == []


# Test 12: Overall database integrity
def test_database_integrity(db):
    result = db.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    assert result == "ok"


# Test 13: Missing encounter reasons preserved
def test_missing_reasons_preserved(datasets):
    _, encounters = datasets

    assert (
        encounters["reason_description"].isna().sum()
        == 2342
    )


# Test 14: Unnecessary identifiers excluded
def test_personal_identifiers_excluded(datasets):
    patients, _ = datasets

    excluded = {
        "ssn",
        "passport",
        "drivers",
        "first",
        "last",
        "address"
    }

    assert excluded.isdisjoint(patients.columns)


# Test 15: Invalid encounter duration rejected
def test_invalid_duration_rejected(datasets):
    patients, _ = datasets
    _, raw_encounters = extract_data()

    invalid = raw_encounters.head(1).copy()

    invalid["START"] = "2025-01-02T10:00:00Z"
    invalid["STOP"] = "2025-01-01T10:00:00Z"

    result = clean_encounters(invalid, patients)

    assert result.empty

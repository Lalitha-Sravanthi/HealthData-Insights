
# HealthData Insights

Healthcare Data Analytics & Automated ETL Platform

## Project Overview

HealthData Insights is an end-to-end healthcare data
analytics project that processes synthetic patient and
encounter records through an automated ETL pipeline,
stores validated records in a relational SQLite database,
and provides interactive analytical dashboards.

The project demonstrates data engineering, SQL analytics,
data quality validation, healthcare business intelligence,
and automated software testing.

## Key Features

- Automated Extract, Transform and Load (ETL) pipeline
- Exploratory data analysis and data profiling
- Data cleaning and validation using Pandas and NumPy
- Relational SQLite database with primary and foreign keys
- Nine SQL analytical queries
- Interactive Streamlit dashboard
- Healthcare utilization and financial analytics
- Patient demographic analysis
- Data quality monitoring
- Interactive year, gender and encounter category filters
- Searchable data explorer and CSV export
- Fifteen automated Pytest tests

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing and analysis |
| NumPy | Numerical validation |
| SQLite | Relational database |
| SQL | Analytical queries |
| Streamlit | Dashboard development |
| Plotly | Interactive visualizations |
| Pytest | Automated testing |
| Git and GitHub | Version control |

## Dataset

Source: Synthea Synthetic Patient Records

https://synthetichealth.github.io/downloads.html

The project uses:

- patients.csv
- encounters.csv

The evaluated dataset contains 121 synthetic patients
and 6,558 healthcare encounters.

Raw datasets are excluded from this repository.

## System Architecture

Raw CSV Files
    |
    v
Data Extraction
    |
    v
Data Cleaning and Transformation
    |
    v
Data Validation and Quality Reporting
    |
    v
SQLite Relational Database
    |
    v
SQL Analytics
    |
    v
Interactive Streamlit Dashboard

## Project Structure

    HealthData-Insights/
    |
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |
    |-- database/
    |   |-- healthcare.db
    |
    |-- src/
    |   |-- explore.py
    |   |-- extract.py
    |   |-- transform.py
    |   |-- load.py
    |   |-- pipeline.py
    |   |-- analytics.py
    |
    |-- sql/
    |   |-- analytics.sql
    |
    |-- tests/
    |   |-- test_pipeline.py
    |
    |-- app.py
    |-- requirements.txt
    |-- .gitignore
    |-- README.md

Data folders and database files are local or generated
artifacts and are not tracked in Git.

## Installation and Execution

### 1. Create a virtual environment

    python -m venv .venv

### 2. Activate the environment on Windows

    .\.venv\Scripts\Activate.ps1

### 3. Install dependencies

    pip install -r requirements.txt

### 4. Prepare the dataset

Download the Synthea sample CSV dataset from the
official website.

Create the data/raw directory and place patients.csv
and encounters.csv inside it.

### 5. Run the ETL pipeline

    python src/pipeline.py

### 6. Execute SQL analytics

    python src/analytics.py

### 7. Launch the dashboard

    python -m streamlit run app.py --server.port 8503

### 8. Execute automated tests

    python -m pytest tests -v

Some regression tests use expected counts from the
evaluated dataset version. These may require updating
when a different dataset is used.

## Verified Results

| Metric | Result |
|---|---:|
| Patient records | 121 |
| Encounter records | 6,558 |
| Total processed records | 6,679 |
| Record retention | 100% |
| Removed records | 0 |
| Foreign key violations | 0 |
| Negative encounter durations | 0 |
| SQL queries executed | 9 |
| Automated tests passed | 15/15 |
| Observed ETL execution time | 0.82 seconds |
| Observed test execution time | 2.08 seconds |

Execution times are measured from local runs and may
vary depending on hardware and dataset size.

## Healthcare Analytical Findings

- Ambulatory encounters represent approximately
  54.59% of recorded healthcare encounters.
- Total synthetic claim costs are approximately
  USD 16.01 million.
- Overall payer coverage is approximately 72.64%.
- Inpatient encounters have the highest average
  claim cost among the evaluated categories.
- End-stage renal disease is the most frequently
  recorded encounter reason.
- 2,342 encounters have missing recorded reasons.
  These records are preserved during transformation.

## Dashboard Modules

1. Overview
2. Financial Analytics
3. Patient Analytics
4. Data Quality
5. Data Explorer

## Data Handling

Unnecessary personal identifiers, including names,
SSNs, passport numbers and street addresses, are
excluded from the processed patient dataset.

The dashboard accesses the database in read-only mode.

## Limitations

- The project uses synthetic healthcare records.
- Results are not representative of actual hospitals
  or healthcare organizations.
- Encounter frequencies do not establish disease
  prevalence or causal relationships.
- Uncovered claim amounts do not necessarily represent
  actual patient out-of-pocket payments.
- Performance has been evaluated on a small dataset.
- Production-scale deployment and clinical validation
  are outside the current project scope.

## Author

Lalitha Sravanthi Irivinti

B.Tech - Mathematics and Computing

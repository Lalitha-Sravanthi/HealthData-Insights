
from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="HealthData Insights",
    page_icon="🏥",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "healthcare.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

@st.cache_data
def load_data(db_version):
    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    try:
        patients = pd.read_sql_query(
            "SELECT * FROM patients", conn
        )

        encounters = pd.read_sql_query(
            "SELECT * FROM encounters", conn
        )

        quality = pd.read_sql_query(
            "SELECT * FROM data_quality", conn
        )

        return patients, encounters, quality

    finally:
        conn.close()


if not DB_PATH.exists():
    st.error(
        "Database not found. Run python src/pipeline.py first."
    )
    st.stop()


patients, encounters, quality = load_data(
    DB_PATH.stat().st_mtime_ns
)

data = encounters.merge(
    patients[
        ["patient_id", "gender", "race",
         "ethnicity", "city"]
    ],
    on="patient_id",
    how="inner",
    validate="many_to_one"
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🏥 HealthData Insights")

st.markdown(
    "Healthcare Data Analytics & Automated ETL Platform"
)

st.caption(
    "Data source: Synthea synthetic healthcare records. "
    "For educational and analytical demonstration only."
)


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

min_year = int(data["encounter_year"].min())
max_year = int(data["encounter_year"].max())

year_range = st.sidebar.slider(
    "Encounter year range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

gender_options = sorted(
    data["gender"].dropna().unique().tolist()
)

selected_genders = st.sidebar.multiselect(
    "Gender",
    options=gender_options,
    default=gender_options
)

class_options = sorted(
    data["encounter_class"].dropna().unique().tolist()
)

selected_classes = st.sidebar.multiselect(
    "Encounter category",
    options=class_options,
    default=class_options
)

if st.sidebar.button("Refresh database"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.divider()

st.sidebar.caption(
    "Technology: Python, Pandas, NumPy, "
    "SQLite, SQL, Streamlit and Plotly"
)


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered = data[
    data["encounter_year"].between(
        year_range[0], year_range[1]
    )
    & data["gender"].isin(selected_genders)
    & data["encounter_class"].isin(selected_classes)
].copy()

filtered_patients = patients[
    patients["patient_id"].isin(
        filtered["patient_id"]
    )
].copy()

if filtered.empty:
    st.warning(
        "No encounters match the selected filters."
    )
    st.stop()


# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

total_patients = filtered["patient_id"].nunique()
total_encounters = len(filtered)

total_cost = filtered["total_claim_cost"].sum()

total_coverage = filtered["payer_coverage"].sum()

uncovered_amount = (
    filtered["uncovered_claim_amount"].sum()
)

average_cost = (
    total_cost / total_encounters
    if total_encounters else 0
)

coverage_percentage = (
    total_coverage / total_cost * 100
    if total_cost else 0
)


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

col1, col2, col3 = st.columns(3)

col1.metric(
    "Patients with encounters",
    f"{total_patients:,}"
)

col2.metric(
    "Total Encounters",
    f"{total_encounters:,}"
)

col3.metric(
    "Total Claim Cost",
    f"${total_cost:,.2f}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Average Claim Cost",
    f"${average_cost:,.2f}"
)

col5.metric(
    "Payer Coverage",
    f"{coverage_percentage:.2f}%"
)

col6.metric(
    "Uncovered Claim Amount",
    f"${uncovered_amount:,.2f}"
)

st.divider()


# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

overview, financial, patient_tab, quality_tab, explorer = (
    st.tabs([
        "Overview",
        "Financial Analytics",
        "Patient Analytics",
        "Data Quality",
        "Data Explorer"
    ])
)


# --------------------------------------------------
# TAB 1: OVERVIEW
# --------------------------------------------------

with overview:

    st.subheader("Healthcare Utilization")

    annual = (
        filtered.groupby("encounter_year")
        .size()
        .reset_index(name="encounters")
        .sort_values("encounter_year")
    )

    fig = px.line(
        annual,
        x="encounter_year",
        y="encounters",
        markers=True,
        title="Annual Healthcare Encounter Trends",
        labels={
            "encounter_year": "Year",
            "encounters": "Encounters"
        }
    )

    st.plotly_chart(
        fig, use_container_width=True
    )

    left, right = st.columns(2)

    categories = (
        filtered.groupby("encounter_class")
        .size()
        .reset_index(name="encounters")
        .sort_values("encounters")
    )

    with left:

        fig = px.bar(
            categories,
            x="encounters",
            y="encounter_class",
            orientation="h",
            color="encounters",
            title="Encounter Distribution",
            labels={
                "encounter_class": "Category",
                "encounters": "Encounters"
            }
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

    with right:

        duration = (
            filtered.groupby("encounter_class")[
                "duration_minutes"
            ]
            .mean()
            .reset_index()
            .sort_values("duration_minutes")
        )

        fig = px.bar(
            duration,
            x="duration_minutes",
            y="encounter_class",
            orientation="h",
            title="Average Encounter Duration",
            labels={
                "duration_minutes": "Minutes",
                "encounter_class": "Category"
            }
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

    monthly = (
        filtered.groupby("encounter_month")
        .size()
        .reset_index(name="encounters")
    )

    monthly["encounter_month"] = pd.to_datetime(
        monthly["encounter_month"],
        format="%Y-%m"
    )

    monthly = monthly.sort_values(
        "encounter_month"
    )

    fig = px.line(
        monthly,
        x="encounter_month",
        y="encounters",
        title="Monthly Healthcare Utilization",
        labels={
            "encounter_month": "Month",
            "encounters": "Encounters"
        }
    )

    st.plotly_chart(
        fig, use_container_width=True
    )

    st.caption(
        "Trend charts show periods with recorded encounters. "
        "Missing periods are not automatically treated as zero."
    )


# --------------------------------------------------
# TAB 2: FINANCIAL ANALYTICS
# --------------------------------------------------

with financial:

    st.subheader("Healthcare Financial Analytics")

    left, right = st.columns(2)

    with left:

        coverage_df = pd.DataFrame({
            "category": [
                "Payer Coverage",
                "Uncovered Amount"
            ],
            "amount": [
                total_coverage,
                uncovered_amount
            ]
        })

        fig = px.pie(
            coverage_df,
            names="category",
            values="amount",
            hole=0.55,
            title="Claim Coverage Distribution"
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

    with right:

        cost_by_class = (
            filtered.groupby("encounter_class")[
                "total_claim_cost"
            ]
            .sum()
            .reset_index()
            .sort_values("total_claim_cost")
        )

        fig = px.bar(
            cost_by_class,
            x="total_claim_cost",
            y="encounter_class",
            orientation="h",
            title="Total Claim Cost by Category",
            labels={
                "total_claim_cost": "Claim Cost (USD)",
                "encounter_class": "Category"
            }
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

    average_costs = (
        filtered.groupby("encounter_class")[
            "total_claim_cost"
        ]
        .mean()
        .reset_index()
        .sort_values("total_claim_cost")
    )

    fig = px.bar(
        average_costs,
        x="total_claim_cost",
        y="encounter_class",
        orientation="h",
        title="Average Claim Cost by Category",
        labels={
            "total_claim_cost": "Average Cost (USD)",
            "encounter_class": "Category"
        }
    )

    st.plotly_chart(
        fig, use_container_width=True
    )

    financial_summary = (
        filtered.groupby("encounter_class")
        .agg(
            encounters=("encounter_id", "count"),
            total_cost=("total_claim_cost", "sum"),
            average_cost=("total_claim_cost", "mean"),
            payer_coverage=("payer_coverage", "sum"),
            uncovered_amount=(
                "uncovered_claim_amount", "sum"
            )
        )
        .reset_index()
        .sort_values(
            "total_cost", ascending=False
        )
    )

    st.subheader("Financial Summary")

    st.dataframe(
        financial_summary.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Uncovered claim amounts are not necessarily "
        "actual patient out-of-pocket payments."
    )


# --------------------------------------------------
# TAB 3: PATIENT ANALYTICS
# --------------------------------------------------

with patient_tab:

    st.subheader("Patient Population Analytics")

    left, right = st.columns(2)

    with left:

        gender_counts = (
            filtered_patients.groupby("gender")
            .size()
            .reset_index(name="patients")
        )

        fig = px.pie(
            gender_counts,
            names="gender",
            values="patients",
            hole=0.45,
            title="Patient Distribution by Gender"
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

    with right:

        race_counts = (
            filtered_patients.groupby("race")
            .size()
            .reset_index(name="patients")
        )

        fig = px.bar(
            race_counts,
            x="race",
            y="patients",
            color="race",
            title="Patient Distribution by Race"
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

    reasons = (
        filtered["reason_description"]
        .dropna()
        .loc[lambda s: s.str.strip() != ""]
        .value_counts()
        .head(10)
        .rename_axis("reason")
        .reset_index(name="frequency")
        .sort_values("frequency")
    )

    if not reasons.empty:

        fig = px.bar(
            reasons,
            x="frequency",
            y="reason",
            orientation="h",
            title="Top 10 Recorded Encounter Reasons",
            height=500
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

    else:
        st.info(
            "No encounter reasons available "
            "for the selected filters."
        )

    utilization = (
        filtered.groupby("gender")
        .agg(
            patients=("patient_id", "nunique"),
            encounters=("encounter_id", "count"),
            claim_cost=("total_claim_cost", "sum")
        )
        .reset_index()
    )

    utilization["encounters_per_patient"] = (
        utilization["encounters"]
        / utilization["patients"]
    )

    st.subheader("Healthcare Utilization by Gender")

    st.dataframe(
        utilization.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Encounter frequencies do not represent "
        "disease prevalence or causal relationships."
    )


# --------------------------------------------------
# TAB 4: DATA QUALITY
# --------------------------------------------------

with quality_tab:

    st.subheader("ETL and Data Quality Monitoring")

    st.caption(
        "These quality metrics refer to the entire "
        "loaded database, independent of dashboard filters."
    )

    original_rows = int(
        quality["original_rows"].sum()
    )

    cleaned_rows = int(
        quality["cleaned_rows"].sum()
    )

    removed_rows = int(
        quality["removed_rows"].sum()
    )

    retention = (
        cleaned_rows / original_rows * 100
        if original_rows else 0
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Original Records",
        f"{original_rows:,}"
    )

    b.metric(
        "Processed Records",
        f"{cleaned_rows:,}"
    )

    c.metric(
        "Removed Records",
        f"{removed_rows:,}"
    )

    d.metric(
        "Retention",
        f"{retention:.2f}%"
    )

    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True
    )

    unmatched = int(
        (~encounters["patient_id"].isin(
            patients["patient_id"]
        )).sum()
    )

    negative_duration = int(
        (encounters["duration_minutes"] < 0).sum()
    )

    duplicate_patients = int(
        patients["patient_id"].duplicated().sum()
    )

    duplicate_encounters = int(
        encounters["encounter_id"].duplicated().sum()
    )

    negative_uncovered = int(
        (encounters["uncovered_claim_amount"] < 0).sum()
    )

    checks = pd.DataFrame({
        "Validation": [
            "Unmatched patient IDs",
            "Negative encounter durations",
            "Duplicate patient IDs",
            "Duplicate encounter IDs",
            "Negative uncovered claim amounts"
        ],
        "Issues detected": [
            unmatched,
            negative_duration,
            duplicate_patients,
            duplicate_encounters,
            negative_uncovered
        ]
    })

    checks["Status"] = checks[
        "Issues detected"
    ].apply(
        lambda x: "PASS" if x == 0 else "REVIEW"
    )

    st.subheader("Data Validation Results")

    st.dataframe(
        checks,
        use_container_width=True,
        hide_index=True
    )

    missing_reasons = int(
        encounters["reason_description"].isna().sum()
    )

    missing_percentage = (
        missing_reasons / len(encounters) * 100
        if len(encounters) else 0
    )

    st.warning(
        f"{missing_reasons:,} encounters "
        f"({missing_percentage:.2f}%) have no recorded "
        "reason. These records are preserved."
    )

    if checks["Issues detected"].sum() == 0:
        st.success(
            "All displayed integrity checks passed."
        )
    else:
        st.error(
            "Some validation checks require review."
        )


# --------------------------------------------------
# TAB 5: DATA EXPLORER
# --------------------------------------------------

with explorer:

    st.subheader("Explore Healthcare Records")

    display_columns = [
        "encounter_id",
        "patient_id",
        "start_time",
        "encounter_class",
        "description",
        "gender",
        "duration_minutes",
        "total_claim_cost",
        "payer_coverage",
        "uncovered_claim_amount",
        "reason_description"
    ]

    search = st.text_input(
        "Search encounter descriptions or reasons"
    )

    display_data = filtered[
        display_columns
    ].copy()

    if search:

        mask = (
            display_data["description"].str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
            |
            display_data[
                "reason_description"
            ].str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        )

        display_data = display_data[mask]

    st.write(
        f"Matching records: {len(display_data):,}"
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Filtered Records (CSV)",
        data=display_data.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="healthcare_filtered_records.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "HealthData Insights | Synthetic Healthcare Analytics "
    "| Python • SQL • SQLite • Streamlit • Plotly"
)


-- Q1: Overall healthcare KPIs

SELECT
    (SELECT COUNT(*) FROM patients) AS total_patients,
    COUNT(*) AS total_encounters,
    ROUND(
        COUNT(*) * 1.0 /
        NULLIF((SELECT COUNT(*) FROM patients), 0), 2
    ) AS encounters_per_patient,
    ROUND(SUM(total_claim_cost), 2) AS total_claim_cost,
    ROUND(AVG(total_claim_cost), 2) AS average_claim_cost,
    ROUND(SUM(payer_coverage), 2) AS total_payer_coverage,
    ROUND(SUM(uncovered_claim_amount), 2)
        AS total_uncovered_amount,
    ROUND(
        SUM(payer_coverage) * 100.0 /
        NULLIF(SUM(total_claim_cost), 0), 2
    ) AS coverage_percentage
FROM encounters;


-- Q2: Encounter distribution by category

SELECT
    encounter_class,
    COUNT(*) AS total_encounters,
    ROUND(AVG(duration_minutes), 2)
        AS average_duration_minutes,
    ROUND(SUM(total_claim_cost), 2)
        AS total_claim_cost
FROM encounters
GROUP BY encounter_class
ORDER BY total_encounters DESC;


-- Q3: Monthly healthcare utilization

SELECT
    encounter_month,
    COUNT(*) AS total_encounters,
    COUNT(DISTINCT patient_id) AS unique_patients,
    ROUND(SUM(total_claim_cost), 2)
        AS total_claim_cost
FROM encounters
GROUP BY encounter_month
ORDER BY encounter_month;


-- Q4: Patient demographics

SELECT
    gender,
    COUNT(*) AS total_patients,
    ROUND(AVG(income), 2) AS average_income,
    ROUND(AVG(healthcare_expenses), 2)
        AS average_healthcare_expenses
FROM patients
GROUP BY gender;


-- Q5: Most frequently recorded encounter reasons

SELECT
    reason_description,
    COUNT(*) AS frequency
FROM encounters
WHERE reason_description IS NOT NULL
    AND TRIM(reason_description) != ''
GROUP BY reason_description
ORDER BY frequency DESC
LIMIT 10;


-- Q6: Highest-cost encounter categories

SELECT
    encounter_class,
    COUNT(*) AS total_encounters,
    ROUND(SUM(total_claim_cost), 2)
        AS total_claim_cost,
    ROUND(AVG(total_claim_cost), 2)
        AS average_claim_cost,
    ROUND(SUM(payer_coverage), 2)
        AS payer_coverage,
    ROUND(SUM(uncovered_claim_amount), 2)
        AS uncovered_amount
FROM encounters
GROUP BY encounter_class
ORDER BY total_claim_cost DESC;


-- Q7: Healthcare utilization by gender

SELECT
    p.gender,
    COUNT(DISTINCT p.patient_id) AS total_patients,
    COUNT(e.encounter_id) AS total_encounters,
    ROUND(
        COUNT(e.encounter_id) * 1.0 /
        NULLIF(COUNT(DISTINCT p.patient_id), 0), 2
    ) AS encounters_per_patient,
    ROUND(SUM(e.total_claim_cost), 2)
        AS total_claim_cost
FROM patients p
LEFT JOIN encounters e
    ON p.patient_id = e.patient_id
GROUP BY p.gender;


-- Q8: Annual healthcare trends

SELECT
    encounter_year,
    COUNT(*) AS total_encounters,
    COUNT(DISTINCT patient_id) AS unique_patients,
    ROUND(SUM(total_claim_cost), 2)
        AS total_claim_cost
FROM encounters
GROUP BY encounter_year
ORDER BY encounter_year;


-- Q9: Data quality summary

SELECT *
FROM data_quality;

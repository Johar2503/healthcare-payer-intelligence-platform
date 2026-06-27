# SOLUTION DOCUMENT

---

**Project Title:** Healthcare Payer Intelligence Platform — HIPAA-Compliant Unified Data Pipeline & Executive Dashboard

**Document Type:** Technical Solution & Compliance Overview

**Prepared For:** Healthcare Payer Organizations / Evaluation Committees

**Date:** June 2026

**Classification:** Confidential — For Organizational Review

---

## 1. EXECUTIVE SUMMARY

Healthcare payer organizations manage member data, plan enrollment, and pharmacy claims across three separate, disconnected systems. The inability to unify this data in real time creates a significant operational blind spot: executives cannot answer fundamental questions — such as which members are highest-cost, what drugs are driving spend, or how risk is distributed across plan types — without days of manual data extraction and merging.

This solution delivers a fully automated, HIPAA-compliant data pipeline that ingests data from all three source systems, applies Safe Harbor de-identification (45 CFR §164.514(b)), and produces a live executive intelligence dashboard. The result is unified, compliance-verified, real-time insight — delivered to non-technical decision makers without requiring any SQL, coding, or data engineering knowledge.

---

## 2. PROBLEM STATEMENT

> *"Healthcare payers manage critical data across siloed systems — member management, enrollment, and pharmacy benefit management (PBM). Today these systems don't talk to each other, making it nearly impossible for executives to get a unified view in real time. Build a HIPAA-compliant data pipeline that synthesizes data from these three domains into a single, queryable layer that powers real-time executive insight. The hard part is not just connecting the data — it's doing it while maintaining strict healthcare compliance and making the output useful for non-technical decision makers."*

### The Core Challenges Identified

| Challenge | Impact |
|---|---|
| Data siloed across 3 systems with no shared layer | No cross-system reporting possible |
| No unified member identifier across systems | Cannot link a member's plan to their drug history |
| Raw data contains Protected Health Information (PHI) | Cannot share or analyze without HIPAA compliance |
| No audit trail | Cannot prove what data was accessed or transformed |
| Executives are non-technical | SQL dashboards or raw data are unusable |

---

## 3. SOLUTION OVERVIEW

The solution is a five-stage data platform built on the Medallion Architecture — a standard used in enterprise healthcare data engineering.

```
SOURCE SYSTEMS          PIPELINE LAYERS              DELIVERY
─────────────           ───────────────              ────────
Member Mgmt  ──┐
               ├──► BRONZE ──► SILVER ──► GOLD ──► DASHBOARD
Enrollment   ──┤    (Ingest)  (HIPAA)   (Unify)   (Executive)
               │
PBM Claims   ──┘
```

### What Each Layer Does

**Bronze Layer**
Ingests all three source CSVs into Parquet format with no transformation. Adds a source system tag and UTC ingestion timestamp to every record. This layer is the immutable raw copy — preserved permanently for audit purposes.

**Silver Layer**
Applies HIPAA Safe Harbor de-identification. All 18 PHI categories defined under 45 CFR §164.514(b) are either removed, hashed, or transformed. Every row is tagged with the compliance method applied. Automated data quality checks run at this stage and halt the pipeline if any check fails.

**Gold Layer**
Joins all three de-identified Silver tables into a single unified member view. Computes executive KPIs: total drug spend, cost of care, high-cost member flags, risk tiers, generic fill rates, and monthly trends. This is the analytics-ready layer that powers the dashboard.

**Executive Dashboard**
A web-based Streamlit application with five tabs — Overview, Pharmacy & Drugs, Members & Risk, Compliance & Audit, and AI Assistant. Designed entirely for non-technical users: plain English labels, dollar-formatted numbers, color-coded risk indicators, one-click drill-downs, and a live AI analyst that answers questions about the data in real time.

---

## 4. DATA USED IN THIS SOLUTION

### 4.1 Source of Data

All data in this solution is **100% synthetically generated**. No real patient data, member records, or healthcare information was used at any point. The synthetic data was produced using the Python `Faker` library (version 24.x) with a fixed random seed (42) to ensure full reproducibility.

The synthetic data is designed to be structurally and statistically realistic — matching the schema, field types, value distributions, and relationships of actual payer system exports. This makes the pipeline, compliance logic, and dashboard directly applicable to real production data with no architectural changes.

---

### 4.2 Source System 1 — Member Management

**What it represents:** A payer's member registry — the authoritative record of who each member is.

**Real-world equivalent:** Systems such as TriZetto Facets, QNXT, or internal CRM/member management platforms.

**Data volume:** 500 member records

**Date range:** Member records created 2020–2022; active through 2025

**Fields and PHI classification:**

| Field | Description | PHI Status |
|---|---|---|
| member_id | Unique member identifier | Hashed in Silver |
| first_name | Member first name | Removed in Silver |
| last_name | Member last name | Removed in Silver |
| date_of_birth | Full date of birth | Converted to age bracket |
| gender | M / F / Other | Retained (non-identifying) |
| ssn_last4 | Last 4 SSN digits | Removed in Silver |
| email | Contact email address | Removed in Silver |
| phone | Phone number | Removed in Silver |
| address_street | Street address | Removed in Silver |
| address_city | City | Removed in Silver |
| address_state | State abbreviation | Retained (state-level geography permitted) |
| address_zip | Full ZIP code | Masked to 3-digit prefix |
| member_status | Active / Inactive / Suspended | Retained |
| primary_care_physician | PCP name | Removed in Silver |
| risk_score | Clinical risk score (0.1–5.0) | Retained |
| created_date | Record creation date | Retained (year only used in analytics) |

---

### 4.3 Source System 2 — Enrollment

**What it represents:** A payer's benefits administration system — tracks which plan each member is enrolled in, when coverage started, and financial terms.

**Real-world equivalent:** Systems such as Benefitfocus, PlanSource, or internally managed enrollment platforms.

**Data volume:** 500 enrollment records (one per member)

**Date range:** Enrollments from 2022–2025

**Fields:**

| Field | Description |
|---|---|
| enrollment_id | Unique enrollment record identifier |
| member_id | Links to member management |
| plan_id | Insurance plan code (PLAN100–PLAN115) |
| plan_type | HMO / PPO / EPO / HDHP |
| coverage_type | Individual / Family / Employee+Spouse / Employee+Children |
| enrollment_date | Date the member enrolled |
| effective_date | Coverage start date |
| termination_date | Coverage end date (null = currently active) |
| employer_group_id | Employer sponsoring the plan |
| premium_amount | Monthly premium ($200–$1,800) |
| deductible | Annual deductible ($500–$5,000) |
| out_of_pocket_max | Annual out-of-pocket maximum ($3,000–$8,700) |
| copay_primary | Primary care visit copay ($10–$40) |
| copay_specialist | Specialist visit copay ($30–$75) |

No PHI fields are present in the Enrollment system (member identity is carried by member_id, which is hashed in Silver).

---

### 4.4 Source System 3 — Pharmacy Benefit Management (PBM)

**What it represents:** Claims data from the pharmacy benefit manager — records every prescription filled by a member.

**Real-world equivalent:** Data feeds from PBMs such as Express Scripts (Evernorth), CVS Caremark, OptumRx, or Medimpact.

**Data volume:** ~5,538 prescription claims

**Date range:** 2023–2025 (every calendar day guaranteed minimum 5 claims)

**Fields:**

| Field | Description |
|---|---|
| claim_id | Unique prescription claim identifier |
| member_id | Links to member management |
| drug_name | Generic drug name |
| ndc_code | National Drug Code |
| drug_tier | Formulary tier (1=preferred generic, 4=specialty) |
| fill_date | Date prescription was filled |
| days_supply | Days of medication in this fill (30/60/90) |
| quantity | Units dispensed |
| pharmacy_npi | NPI number of dispensing pharmacy |
| pharmacy_state | State where prescription was filled |
| total_cost | Total cost of prescription |
| member_pay | Member out-of-pocket cost |
| plan_pay | Amount paid by the insurance plan |
| is_generic | True if a generic drug was dispensed |
| therapeutic_class | Drug category |

**Drugs included (20 common payer formulary drugs):**

| Drug | Therapeutic Class |
|---|---|
| Lisinopril | Cardiovascular |
| Metformin | Diabetes |
| Atorvastatin | Cardiovascular |
| Amlodipine | Cardiovascular |
| Metoprolol | Cardiovascular |
| Omeprazole | Gastrointestinal |
| Levothyroxine | Thyroid |
| Albuterol | Respiratory |
| Gabapentin | Pain Management |
| Hydrochlorothiazide | Cardiovascular |
| Sertraline | Mental Health |
| Losartan | Cardiovascular |
| Montelukast | Respiratory |
| Pantoprazole | Gastrointestinal |
| Escitalopram | Mental Health |
| Rosuvastatin | Cardiovascular |
| Bupropion | Mental Health |
| Duloxetine | Mental Health |
| Furosemide | Cardiovascular |
| Carvedilol | Cardiovascular |

**Geographic coverage:** 10 U.S. states — CA, TX, NY, FL, IL, PA, OH, GA, NC, MI

---

## 5. HIPAA COMPLIANCE

### 5.1 Compliance Standard

This solution implements the **HIPAA Privacy Rule — Safe Harbor Method** as defined under **45 CFR §164.514(b)**. Under this standard, health information is considered de-identified — and therefore no longer subject to HIPAA restrictions — when all 18 specified categories of PHI are removed or transformed such that the remaining information cannot reasonably be used to identify an individual.

### 5.2 De-identification Methods Applied

**SHA-256 Hashing of Member IDs**
All member identifiers are replaced with a cryptographic hash token. The SHA-256 algorithm produces a deterministic, one-way 64-character digest. A 12-character prefix is stored as `ANON_<prefix>`. This means:
- The original member ID is permanently discarded from the analytics layer
- The same member ID always produces the same token (enabling consistent joins)
- It is mathematically infeasible to reverse the hash to discover the original ID
- The token is consistent across all three tables — enabling cross-table joins without PHI

**Age Bracketing**
Date of birth is converted to a decade-wide age bracket (e.g., 40–49, 70–79). Members aged 90 or older are grouped into a single "90+" bracket, as required by the Safe Harbor standard (which prohibits ages ≥90 being reported precisely).

**ZIP Code Generalization**
Full 5-digit ZIP codes are truncated to a 3-digit geographic prefix (e.g., 90210 → "902XX"). This satisfies the Safe Harbor requirement that geographic units smaller than a state must have populations of at least 20,000 people, which is met by all 3-digit ZIP prefixes.

**Direct Removal**
Eight columns are physically dropped from the Silver dataset: `first_name`, `last_name`, `email`, `phone`, `address_street`, `address_city`, `ssn_last4`, `primary_care_physician`.

### 5.3 All 18 Safe Harbor Identifiers — Complete Status

| # | PHI Category | Status | Action Taken |
|---|---|---|---|
| 1 | Names | Removed | first_name, last_name dropped |
| 2 | Geographic subdivisions < state | Handled | Street + city removed; ZIP → 3-digit prefix |
| 3 | Dates (except year) | Handled | DOB → decade age bracket (e.g., 40–49) |
| 4 | Phone numbers | Removed | phone column dropped |
| 5 | Fax numbers | N/A | Not present in source data |
| 6 | Email addresses | Removed | email column dropped |
| 7 | Social Security numbers | Removed | ssn_last4 dropped |
| 8 | Medical record numbers | Hashed | member_id → SHA-256 token (ANON_...) |
| 9 | Health plan beneficiary numbers | Hashed | member_id → SHA-256 token in all 3 tables |
| 10 | Account numbers | Hashed | Covered under member_id hashing |
| 11 | Certificate/license numbers | N/A | Not present in source data |
| 12 | Vehicle identifiers | N/A | Not present in source data |
| 13 | Device identifiers | N/A | Not present in source data |
| 14 | Web URLs | N/A | Not present in source data |
| 15 | IP addresses | N/A | Not present in source data |
| 16 | Biometric identifiers | N/A | Not present in source data |
| 17 | Full-face photographs | N/A | Not present in source data |
| 18 | Any other unique identifying number | Hashed | Physician name removed; all IDs hashed |

### 5.4 Architectural Compliance Guarantee

De-identification is enforced at the **Silver layer** — before any analytics, joins, or reporting occur. This means:

- The **Gold layer** only processes already de-identified data
- The **Dashboard** never touches, displays, or transmits any PHI
- Re-identification is not reasonably practicable at any downstream stage

This is a structural guarantee, not a policy one — the PHI does not exist in the analytics layer because it was never written there.

### 5.5 Audit Trail

Every pipeline execution writes timestamped records to `logs/audit_log.jsonl`:
- Which layer ran (Bronze / Silver / Gold)
- Which table was processed
- How many rows were processed
- What source system the data came from (Bronze only)
- UTC timestamp of processing

This immutable log satisfies HIPAA's requirement for a documented audit trail of data access and transformation.

---

## 6. HOW THE SOLUTION SOLVES THE PROBLEM

### Problem: "Systems don't talk to each other"

**Solution:** The Gold layer joins all three source systems on a common anonymized member key (`member_id_hashed`). The result — `unified_member_view.parquet` — is a single table combining every member's demographics, plan details, and complete drug spend history.

Before this solution, answering *"What is the average drug spend for high-risk HMO members in California?"* required manual extraction from three systems. After: it is a 2-second filter on the dashboard.

---

### Problem: "Making it nearly impossible for executives to get a unified view in real time"

**Solution:** The Streamlit dashboard loads from pre-computed Gold Parquet files. All 8 KPIs, all charts, all drill-downs, and all filters respond instantly. No SQL, no waiting for reports, no analyst required.

---

### Problem: "Maintaining strict healthcare compliance"

**Solution:** HIPAA Safe Harbor de-identification is implemented as a mandatory pipeline stage. The pipeline will not proceed past Silver if any data quality check fails. Every row carries a compliance tag. The Compliance & Audit tab provides live, auditable proof — not just a compliance claim.

---

### Problem: "Making the output useful for non-technical decision makers"

**Solution:** The dashboard was designed specifically for executives with no data background:
- All numbers formatted in plain language ($1,234,567 not 1234567.23)
- Risk tiers labeled Low / Medium / High (not numeric scores)
- One-click drill-downs (click a bar → see the breakdown, no query needed)
- Sidebar filters with plain English labels
- No SQL, no code, no technical knowledge required to use it
- **AI Assistant tab** — executives can ask questions in plain English and receive instant, data-backed answers from a live Claude-powered analyst

---

## 7. METRICS AND KEY INSIGHTS DELIVERED

The platform delivers the following metrics in real time:

| Metric | Description |
|---|---|
| Total Members | Count of all members in the selected filter |
| Active Members | Members with Active status |
| Total Drug Spend | Sum of all prescription costs (plan + member) |
| Avg Monthly Premium | Mean monthly insurance premium |
| Avg Cost of Care | Mean of (premium + drug spend) per member |
| High-Cost Members | Count of members in top 10% of drug spend |
| Generic Fill Rate | % of prescriptions filled with generic drugs |
| Avg Risk Score | Mean clinical risk score |
| Drug Spend by Therapeutic Class | Which disease categories drive the most spend |
| Drug Spend by Tier | Spend breakdown by formulary tier (1–4) |
| Monthly Drug Trend | Plan vs member cost trend over time |
| Generic vs Brand Trend | Fill rate trend over time |
| Risk Tier Distribution | % Low / Medium / High risk members |
| Age Bracket Distribution | Member count by decade of age |
| Geographic Distribution | Drug spend and member count by state |

---

## 8. TECHNOLOGY STACK

| Component | Technology | Purpose |
|---|---|---|
| Data Generation | Python 3.12, Faker 24.x | Synthetic source data |
| Data Pipeline | Python 3.12, pandas 2.x | ETL processing |
| Storage | Apache Parquet | Columnar analytics storage |
| Hashing | SHA-256 (Python hashlib) | HIPAA-compliant ID anonymization |
| Dashboard | Streamlit 1.43.2 | Web-based executive UI |
| Visualizations | Plotly 5.x | Interactive charts |
| AI Assistant | Anthropic Claude (claude-haiku-4-5-20251001) | Live data Q&A for non-technical users |
| Production Equivalent | Apache Spark / Databricks | Same medallion architecture at scale |
| Audit Logging | JSONL flat file | Immutable pipeline audit trail |

---

## 9. AI ASSISTANT

### 9.1 Overview

The platform includes a live AI Assistant powered by **Claude (Anthropic)** — integrated directly into the executive dashboard as a fifth tab. It allows executives and analysts to ask questions about the dashboard data in plain English and receive instant, accurate answers backed by real filtered data.

### 9.2 How It Works

When a user opens the AI Assistant tab, the system builds a real-time context snapshot from the currently filtered Gold layer data — including total members, drug spend, plan breakdowns, risk tiers, top drugs, and geographic distribution. This snapshot is passed to the Claude model along with the user's question, enabling the AI to answer with precise, current numbers rather than generic responses.

### 9.3 Capabilities

| Feature | Detail |
|---|---|
| Model | claude-haiku-4-5-20251001 (Anthropic) |
| Data awareness | Reads live filtered dashboard data on every query |
| Quick questions | 8 suggested questions always visible above the input box |
| Persistent history | Full conversation history maintained during the session |
| Scope restriction | Answers only dashboard data and business insight questions |
| Clear chat | Users can reset the conversation at any time |

### 9.4 Example Questions

- *"What is the total drug spend?"*
- *"Which plan type has the highest average spend?"*
- *"How many high-cost members are there?"*
- *"Which therapeutic class drives the most cost?"*
- *"How are member IDs protected under HIPAA?"*
- *"What does the Compliance tab prove?"*

### 9.5 Security

The API key is stored exclusively in Streamlit Cloud secrets and never committed to source control. The assistant is scoped to business and data questions only — technical implementation details are intentionally outside its scope.

---

## 10. PRODUCTION READINESS


This solution is designed so that migrating from the local prototype to a production Databricks/Spark environment requires only replacing `pandas` DataFrames with PySpark DataFrames. The pipeline logic, HIPAA transformations, and medallion architecture are identical. Comments in each pipeline file explicitly note the equivalent Databricks notebook and PySpark transformation.

For a production deployment, the recommended stack would be:
- **Azure Databricks** or **AWS EMR** for pipeline execution
- **Delta Lake** instead of Parquet (adds ACID transactions and time travel)
- **Azure Data Lake Storage Gen2** or **AWS S3** for storage
- **Apache Airflow** or **Databricks Workflows** for pipeline scheduling
- **Power BI** or **Tableau** as an alternative to Streamlit for the executive layer

---

## 11. DATA DISCLAIMER

All data used in this solution is **100% synthetic and generated programmatically**. It does not represent any real individual, patient, member, healthcare organization, employer, pharmacy, or insurance plan. Any resemblance to real persons or organizations is entirely coincidental and is a result of the statistical realism of the Faker library.

This solution was built to demonstrate pipeline architecture, HIPAA compliance logic, and executive analytics capabilities. It is ready to be connected to real payer source systems by replacing the synthetic CSV inputs with real system exports — all compliance logic, transformations, and dashboard visualizations apply identically.

---

## 12. COMPLIANCE STATEMENT

This pipeline implements HIPAA Safe Harbor de-identification as defined under **45 CFR §164.514(b)**. All 18 categories of Protected Health Information are either removed, cryptographically hashed, or statistically transformed before any analytics layer processes the data. The Gold analytics layer and executive dashboard operate exclusively on de-identified information. Re-identification of individual members from the analytics layer is not reasonably practicable, satisfying the requirements of the Safe Harbor standard.

An immutable audit trail is maintained for every pipeline execution, recording the layer, table, row count, source system, and UTC timestamp of all data processing events.

---

*Document prepared as part of the Healthcare Payer Intelligence Platform solution.*
*For technical questions, refer to the accompanying README.md and pipeline source code.*

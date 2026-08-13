# Healthcare Payer Intelligence Platform
### HIPAA-Compliant Unified Data Pipeline & Executive Dashboard

---

## Overview

This solution addresses a critical operational challenge faced by healthcare payer organizations: critical member, enrollment, and pharmacy data lives in three completely separate, disconnected systems — making it nearly impossible for executives to get a unified, real-time view of their population health and drug spend.

This platform ingests data from all three source systems, applies strict HIPAA Safe Harbor de-identification, and delivers a live executive dashboard — all in a single automated pipeline.

---

## Live Demo

**[Launch Dashboard →](https://healthcare-payer-dashboard.streamlit.app/)**

No login. No installation. Open the link and explore.
- Filter by plan type, state, date, and risk tier
- Drill into any chart with one click
- Visit the **Compliance** tab to see live HIPAA de-identification evidence
- Visit the **AI Assistant** tab to ask questions about the data in plain English

---

## Problem Statement

> *"Healthcare payers manage critical data across siloed systems — member management, enrollment, and pharmacy benefit management (PBM). Today these systems don't talk to each other, making it nearly impossible for executives to get a unified view in real time. Build a HIPAA-compliant data pipeline that synthesizes data from these three domains into a single, queryable layer that powers real-time executive insight. The hard part is not just connecting the data — it's doing it while maintaining strict healthcare compliance and making the output useful for non-technical decision makers."*

---

## Solution Architecture

The solution follows the **Medallion Architecture** (Bronze → Silver → Gold), a standard pattern used in enterprise data engineering for progressive data refinement.

```
┌─────────────────────────────────────────────────────────────────┐
│                        SOURCE SYSTEMS                           │
│  ┌──────────────────┐ ┌──────────────┐ ┌─────────────────────┐ │
│  │ Member Management│ │  Enrollment  │ │  PBM (Pharmacy      │ │
│  │     System       │ │    System    │ │  Benefit Manager)   │ │
│  └────────┬─────────┘ └──────┬───────┘ └──────────┬──────────┘ │
└───────────┼──────────────────┼───────────────────-─┼───────────┘
            │                  │                      │
            ▼                  ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                     BRONZE LAYER (02_bronze.py)                 │
│  Raw ingestion — CSV → Parquet + source system tag + timestamp  │
│  No transformation. Preserved for audit trail.                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                     SILVER LAYER (03_silver.py)                 │
│  HIPAA Safe Harbor de-identification (45 CFR §164.514(b))       │
│  • SHA-256 hash all member IDs                                  │
│  • Remove 8 direct PHI columns                                  │
│  • Convert DOB → decade age bracket                             │
│  • Mask ZIP code to 3-digit prefix                              │
│  • Tag every row: _hipaa_method = SafeHarbor_45CFR164.514b      │
│  • Run 4 automated data quality checks                          │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      GOLD LAYER (04_gold.py)                    │
│  Join all 3 de-identified tables into one unified member view   │
│  • Compute KPIs: total spend, risk tiers, high-cost flags       │
│  • Monthly drug trend aggregations                              │
│  • Top drugs by spend and therapeutic class                     │
│  • Executive aggregates by plan type and state                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                  EXECUTIVE DASHBOARD (05_dashboard.py)          │
│  Streamlit web application — 5 tabs                             │
│  • Overview: KPIs, enrollment trends, risk distribution         │
│  • Pharmacy & Drugs: spend by class, tier, monthly trends       │
│  • Members & Risk: age brackets, states, high-cost members      │
│  • Compliance & Audit: live HIPAA evidence + audit log          │
│  • AI Assistant: Claude-powered analyst for live data Q&A       │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Sources

### Source System 1 — Member Management
**File:** `data/raw/member_management.csv`
**Simulates:** Export from a payer's member registry / CRM system

| Column | Type | Description |
|---|---|---|
| member_id | String | Unique member identifier (MBR00001–MBR00500) |
| first_name | String | Member first name (PHI — removed in Silver) |
| last_name | String | Member last name (PHI — removed in Silver) |
| date_of_birth | Date | Full DOB (PHI — converted to age bracket in Silver) |
| gender | String | M / F / Other |
| ssn_last4 | String | Last 4 digits of SSN (PHI — removed in Silver) |
| email | String | Contact email (PHI — removed in Silver) |
| phone | String | Phone number (PHI — removed in Silver) |
| address_street | String | Street address (PHI — removed in Silver) |
| address_city | String | City (PHI — removed in Silver) |
| address_state | String | State abbreviation (retained) |
| address_zip | String | Full ZIP code (PHI — masked to 3-digit prefix in Silver) |
| member_status | String | Active / Inactive / Suspended |
| primary_care_physician | String | PCP name (PHI — removed in Silver) |
| risk_score | Float | Clinical risk score (0.1 – 5.0) |
| created_date | Date | Record creation date |

**Volume:** 500 members

---

### Source System 2 — Enrollment
**File:** `data/raw/enrollment.csv`
**Simulates:** Export from a payer's benefits administration / enrollment system

| Column | Type | Description |
|---|---|---|
| enrollment_id | String | Unique enrollment record (ENR000001–ENR000500) |
| member_id | String | Foreign key to member management |
| plan_id | String | Insurance plan identifier (PLAN100–PLAN115) |
| plan_type | String | HMO / PPO / EPO / HDHP |
| coverage_type | String | Individual / Family / Employee+Spouse / Employee+Children |
| enrollment_date | Date | Date member enrolled |
| effective_date | Date | Coverage start date |
| termination_date | Date | Coverage end date (null if active) |
| employer_group_id | String | Employer group (GRP1000–GRP1050) |
| premium_amount | Float | Monthly premium ($200–$1,800) |
| deductible | Integer | Annual deductible ($500–$5,000) |
| out_of_pocket_max | Integer | Annual OOP max ($3,000–$8,700) |
| copay_primary | Integer | Primary care copay ($10–$40) |
| copay_specialist | Integer | Specialist copay ($30–$75) |

**Volume:** 500 enrollment records (one per member)

---

### Source System 3 — Pharmacy Benefit Management (PBM)
**File:** `data/raw/pbm_claims.csv`
**Simulates:** Export from a PBM system (e.g., Express Scripts, CVS Caremark)

| Column | Type | Description |
|---|---|---|
| claim_id | String | Unique claim identifier |
| member_id | String | Foreign key to member management |
| drug_name | String | Generic drug name (20 common drugs) |
| ndc_code | String | National Drug Code |
| drug_tier | Integer | Formulary tier (1–4; higher = more expensive) |
| fill_date | Date | Prescription fill date |
| days_supply | Integer | Days of medication supplied (30/60/90) |
| quantity | Integer | Units dispensed |
| pharmacy_npi | String | Dispensing pharmacy NPI number |
| pharmacy_state | String | State where pharmacy is located |
| total_cost | Float | Total prescription cost |
| member_pay | Float | Member out-of-pocket portion |
| plan_pay | Float | Plan-paid portion |
| is_generic | Boolean | True if generic drug dispensed |
| therapeutic_class | String | Drug category (7 classes) |

**Volume:** ~5,538 claims (2023–2025, minimum 5 claims per calendar day)

**Drugs covered (20):**
Lisinopril, Metformin, Atorvastatin, Amlodipine, Metoprolol, Omeprazole, Levothyroxine, Albuterol, Gabapentin, Hydrochlorothiazide, Sertraline, Losartan, Montelukast, Pantoprazole, Escitalopram, Rosuvastatin, Bupropion, Duloxetine, Furosemide, Carvedilol

**Therapeutic classes (7):**
Cardiovascular, Diabetes, Mental Health, Respiratory, Pain Management, Thyroid, Gastrointestinal

---

## Data Pipeline — Stage by Stage

### Stage 1: Data Generation (`01_generate_data.py`)
Generates realistic synthetic data using the Python `Faker` library with a fixed random seed (42) for reproducibility. Produces the three source CSVs in `data/raw/`. Every calendar day in 2023–2025 is guaranteed at least 5 PBM claims so that time-series filters always return meaningful data.

### Stage 2: Bronze Layer (`02_bronze.py`)
Ingests the three CSVs as-is into Parquet format. Adds two metadata columns to every record:
- `_source_system` — which system the record came from
- `_ingestion_time` — UTC timestamp of ingestion

No transformation is applied. Bronze is the raw, immutable audit copy.

### Stage 3: Silver Layer (`03_silver.py`)
Applies HIPAA Safe Harbor de-identification (45 CFR §164.514(b)):

**PHI Removed:**
`first_name`, `last_name`, `email`, `phone`, `address_street`, `address_city`, `ssn_last4`, `primary_care_physician`, `date_of_birth`, `address_zip`

**PHI Transformed:**
- `member_id` → SHA-256 hash → 12-char prefix stored as `ANON_<hash>`
- `date_of_birth` → decade age bracket (e.g., 40–49, 70–79; ages ≥90 → "90+")
- `address_zip` → 3-digit prefix + "XX" (e.g., 90210 → "902XX")

**Tags applied to every row:**
- `_hipaa_method = SafeHarbor_45CFR164.514b`
- `_silver_processed_time = <UTC timestamp>`

**Automated data quality checks (run every pipeline execution):**
1. No null member IDs in silver_members
2. Enrollment effective dates not in the future
3. All drug costs are positive values
4. plan_pay + member_pay = total_cost (tolerance ±$0.02)

### Stage 4: Gold Layer (`04_gold.py`)
Joins all three de-identified Silver tables on `member_id`. Computes:
- `total_drug_spend` per member (sum of all claims)
- `total_cost_of_care` (premium + drug spend)
- `is_high_cost_member` (top 10% by drug spend)
- `risk_tier` (Low / Medium / High based on risk_score)
- `generic_fill_rate` (percentage of generic fills)
- Monthly drug trend aggregations by year-month
- Top drugs ranked by total spend
- Executive aggregates by plan type and state

**Gold output tables:**
| Table | Description |
|---|---|
| `unified_member_view.parquet` | One row per member — full joined view |
| `executive_aggregates.parquet` | KPIs by plan type and state |
| `monthly_drug_trend.parquet` | Month-by-month drug spend trend |
| `top_drugs.parquet` | Drug spend ranked by cost |

---

## HIPAA Compliance

### Standard Applied
**HIPAA Privacy Rule — Safe Harbor Method**
**45 CFR §164.514(b)**

### All 18 Safe Harbor Identifiers — Status

| # | PHI Category | Status | Action |
|---|---|---|---|
| 1 | Names | Removed | first_name, last_name dropped |
| 2 | Geographic subdivisions smaller than state | Handled | Street + city removed; ZIP → 3-digit prefix |
| 3 | Dates except year | Handled | DOB → decade age bracket |
| 4 | Phone numbers | Removed | phone column dropped |
| 5 | Fax numbers | N/A | Not present in payer data |
| 6 | Email addresses | Removed | email column dropped |
| 7 | Social Security numbers | Removed | ssn_last4 dropped |
| 8 | Medical record numbers | Hashed | member_id → SHA-256 token |
| 9 | Health plan beneficiary numbers | Hashed | member_id → SHA-256 token in all 3 tables |
| 10 | Account numbers | Hashed | Covered under member_id hashing |
| 11 | Certificate/license numbers | N/A | Not present in payer data |
| 12 | Vehicle identifiers | N/A | Not present in payer data |
| 13 | Device identifiers | N/A | Not present in payer data |
| 14 | Web URLs | N/A | Not present in payer data |
| 15 | IP addresses | N/A | Not present in payer data |
| 16 | Biometric identifiers | N/A | Not present in payer data |
| 17 | Full-face photographs | N/A | Not present in payer data |
| 18 | Any other unique identifying number | Hashed | Physician name removed; all IDs hashed |

### De-identification Proof
The dashboard "Compliance & Audit" tab provides live, interactive evidence:
1. Side-by-side Bronze vs Silver column comparison (PHI visible in Bronze, absent in Silver)
2. Interactive SHA-256 hash demonstration
3. Live data quality check results against actual parquet files
4. Sample de-identified Silver records (no PHI visible)
5. Full audit trail in `logs/audit_log.jsonl`

---

## Dashboard Features

**Tab 1 — Overview**
- 8 KPI cards: Total Members, Active Members, Total Drug Spend, Avg Monthly Premium, Avg Cost of Care, High-Cost Members, Generic Fill Rate, Avg Risk Score
- Enrollment trend by plan type (monthly)
- Member status distribution (Active/Inactive/Suspended)
- Interactive calendar — click any day to filter all metrics to that date

**Tab 2 — Pharmacy & Drugs**
- Drug spend by therapeutic class (bar chart)
- Monthly drug spend trend (plan vs member cost)
- Generic vs Brand fill rate over time
- Drug tier cost analysis
- Click any chart to drill down into detailed member-level data

**Tab 3 — Members & Risk**
- Risk tier distribution (Low/Medium/High)
- High-cost member analysis
- Age bracket distribution
- Geographic member distribution by state
- Click any chart to drill down

**Tab 4 — Compliance & Audit**
- Live HIPAA evidence panels
- SHA-256 hash demo
- 18 Safe Harbor identifiers checklist
- Data quality check results
- Sample de-identified records
- Pipeline audit log (last 25 events)

**Tab 5 — AI Assistant**
- Powered by Claude (Anthropic) — claude-haiku-4-5-20251001
- Reads live filtered dashboard data in real time
- 8 quick-select suggested questions always visible
- Plain English Q&A — no SQL or technical knowledge needed
- Scoped strictly to dashboard data and business insights
- Persistent chat history with clear chat option
- Example questions:
  - *"Which plan type has the highest drug spend?"*
  - *"How many members are in the high-risk tier?"*
  - *"What does HIPAA Safe Harbor protect?"*

**Sidebar Filters (applied globally):**
- Date range selector (2023–2025)
- Plan type (HMO / PPO / EPO / HDHP)
- Member status (Active / Inactive / Suspended)
- State selector
- Drug tier (1–4)

---

## Technology Stack

| Component | Technology |
|---|---|
| Data Generation | Python 3.12, Faker 24.x |
| Data Pipeline | Python 3.12, pandas 2.x |
| Storage Format | Apache Parquet |
| Dashboard | Streamlit 1.43.2 |
| Visualizations | Plotly 5.x |
| Hashing | hashlib (SHA-256, Python standard library) |
| AI Assistant | Anthropic Claude (claude-haiku-4-5-20251001) |
| Production Equivalent | Apache Spark / Databricks (medallion architecture) |

---

## File Structure

```
Problem Statement/
├── local_dev/
│   ├── 01_generate_data.py      # Stage 1: Synthetic data generation
│   ├── 02_bronze.py             # Stage 2: Raw ingestion → Parquet
│   ├── 03_silver.py             # Stage 3: HIPAA de-identification
│   ├── 04_gold.py               # Stage 4: Unified analytics layer
│   ├── 05_dashboard.py          # Executive dashboard (Streamlit)
│   ├── run_pipeline.py          # Master runner (all 4 stages)
│   ├── data/
│   │   ├── raw/                 # Source CSVs (Bronze input)
│   │   │   ├── member_management.csv
│   │   │   ├── enrollment.csv
│   │   │   └── pbm_claims.csv
│   │   ├── bronze/              # Raw Parquet + metadata
│   │   ├── silver/              # De-identified Parquet
│   │   └── gold/                # Unified analytics tables
│   └── logs/
│       └── audit_log.jsonl      # Immutable pipeline audit trail
└── Launch Dashboard.bat         # One-click dashboard launcher (Windows)
```

---

## How to Run

### Prerequisites
```
Python 3.10+
pip install streamlit pandas plotly pyarrow faker anthropic
```

### Run the full pipeline
```bash
cd local_dev
python run_pipeline.py
```

### Launch the dashboard
```bash
python -m streamlit run 05_dashboard.py --server.port 8503
```
Or double-click `Launch Dashboard.bat` on Windows.

---

## Key Metrics Delivered

| Metric | Source |
|---|---|
| Total drug spend across all members | Gold — unified_member_view |
| Average monthly premium by plan type | Gold — executive_aggregates |
| High-cost member identification (top 10%) | Gold — is_high_cost_member flag |
| Generic fill rate | Gold — generic_fill_rate |
| Monthly drug spend trend | Gold — monthly_drug_trend |
| Risk score distribution | Gold — risk_tier |
| Cost per member per day | Silver — cost_per_day |
| Plan vs member cost split | Silver — plan_pay / member_pay |

---

## Data Disclaimer

All data used in this solution is **100% synthetic**. It was generated programmatically using the Python `Faker` library with a fixed random seed. No real patient, member, or healthcare data was used at any point. The solution is designed to demonstrate the architecture, HIPAA compliance logic, and analytics capabilities that would apply to real payer data.

---

## Compliance Statement

This pipeline implements HIPAA Safe Harbor de-identification as defined under 45 CFR §164.514(b). All 18 categories of Protected Health Information (PHI) are either removed, transformed, or confirmed absent from the source data before any analytics or reporting layer processes the data. The Gold layer and dashboard operate exclusively on de-identified data, making re-identification of individual members not reasonably practicable.

---

*Healthcare Payer Intelligence Platform — Built to solve the unified payer data problem while maintaining strict HIPAA compliance and delivering actionable executive insight.*

<!-- CI branch-protection verification test, safe to delete after confirming -->

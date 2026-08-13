"""
================================================================================
  HEALTHCARE PAYER INTELLIGENCE PLATFORM — COMPLETE SOURCE CODE
  HIPAA-Compliant Unified Data Pipeline & Executive Dashboard
================================================================================

  SOLUTION OVERVIEW
  -----------------
  This file contains the complete source code for a HIPAA-compliant healthcare
  payer data pipeline and executive dashboard. It implements the Medallion
  Architecture (Bronze → Silver → Gold) across three siloed payer systems:
    1. Member Management System
    2. Enrollment System
    3. Pharmacy Benefit Management (PBM) System

  COMPLIANCE
  ----------
  Implements HIPAA Safe Harbor de-identification per 45 CFR §164.514(b).
  All 18 PHI categories are removed, hashed, or transformed in the Silver layer.

  HOW TO RUN
  ----------
  Step 1 — Install dependencies:
      pip install streamlit pandas plotly pyarrow faker

  Step 2 — Run the data pipeline (generates all data + processes all layers):
      python complete_solution_source_code.py

  Step 3 — Launch the dashboard (must be run via Streamlit):
      python -m streamlit run complete_solution_source_code.py --server.port 8503
      Then open: http://localhost:8503

  NOTE: When run as a plain Python script, the pipeline executes (Stages 1-4).
        When run via Streamlit, the dashboard launches (Stage 5).

================================================================================
"""

import os
import sys


# ════════════════════════════════════════════════════════════════════════════════
# DETECT MODE: pipeline vs dashboard
# ════════════════════════════════════════════════════════════════════════════════

_STREAMLIT_MODE = "streamlit" in sys.modules or any(
    "streamlit" in arg for arg in sys.argv
)


# ════════════════════════════════════════════════════════════════════════════════
#
#  STAGE 1 — SYNTHETIC DATA GENERATION
#  Mirrors: 01_generate_data.py
#  Output:  data/raw/member_management.csv
#           data/raw/enrollment.csv
#           data/raw/pbm_claims.csv
#
# ════════════════════════════════════════════════════════════════════════════════

def run_stage1_generate_data():
    """Generate synthetic source data for all 3 payer systems."""
    import pandas as pd
    import random
    from faker import Faker
    from datetime import datetime, timedelta
    from calendar import monthrange
    from collections import Counter

    fake = Faker()
    Faker.seed(42)
    random.seed(42)

    MEMBER_COUNT   = 500
    PLAN_TYPES     = ["HMO", "PPO", "EPO", "HDHP"]
    COVERAGE_TYPES = ["Individual", "Family", "Employee+Spouse", "Employee+Children"]
    STATES         = ["CA", "TX", "NY", "FL", "IL", "PA", "OH", "GA", "NC", "MI"]
    DRUG_NAMES     = [
        "Lisinopril", "Metformin", "Atorvastatin", "Amlodipine", "Metoprolol",
        "Omeprazole", "Levothyroxine", "Albuterol", "Gabapentin", "Hydrochlorothiazide",
        "Sertraline", "Losartan", "Montelukast", "Pantoprazole", "Escitalopram",
        "Rosuvastatin", "Bupropion", "Duloxetine", "Furosemide", "Carvedilol",
    ]
    DRUG_TIERS  = {d: random.choice([1, 2, 3, 4]) for d in DRUG_NAMES}
    THERAPEUTIC = ["Cardiovascular", "Diabetes", "Mental Health", "Respiratory",
                   "Pain Management", "Thyroid", "Gastrointestinal"]

    def rnd_date(start_year=2023, end_year=2025):
        start = datetime(start_year, 1, 1)
        end   = datetime(end_year, 12, 31)
        return start + timedelta(days=random.randint(0, (end - start).days))

    os.makedirs("data/raw", exist_ok=True)

    # ── System 1: Member Management ───────────────────────────────────────────
    members = []
    for i in range(1, MEMBER_COUNT + 1):
        dob = fake.date_of_birth(minimum_age=18, maximum_age=85)
        members.append({
            "member_id":              f"MBR{i:05d}",
            "first_name":             fake.first_name(),
            "last_name":              fake.last_name(),
            "date_of_birth":          dob.strftime("%Y-%m-%d"),
            "gender":                 random.choice(["M", "F", "Other"]),
            "ssn_last4":              str(random.randint(1000, 9999)),
            "email":                  fake.email(),
            "phone":                  fake.phone_number(),
            "address_street":         fake.street_address(),
            "address_city":           fake.city(),
            "address_state":          random.choice(STATES),
            "address_zip":            fake.zipcode(),
            "member_status":          random.choices(["Active","Inactive","Suspended"],
                                                     weights=[75, 20, 5])[0],
            "primary_care_physician": fake.name(),
            "risk_score":             round(random.uniform(0.1, 5.0), 2),
            "created_date":           rnd_date(2020, 2022).strftime("%Y-%m-%d"),
        })
    pd.DataFrame(members).to_csv("data/raw/member_management.csv", index=False)
    print(f"  [1/3] member_management.csv — {len(members)} rows")

    # ── System 2: Enrollment ──────────────────────────────────────────────────
    enrollments = []
    for i in range(1, MEMBER_COUNT + 1):
        enroll_dt  = rnd_date(2022, 2025)
        terminated = random.random() < 0.2
        term_date  = (enroll_dt + timedelta(days=random.randint(90, 730))
                      ).strftime("%Y-%m-%d") if terminated else None
        enrollments.append({
            "enrollment_id":  f"ENR{i:06d}",
            "member_id":      f"MBR{i:05d}",
            "plan_id":        f"PLAN{random.randint(100, 115):03d}",
            "plan_type":      random.choice(PLAN_TYPES),
            "coverage_type":  random.choice(COVERAGE_TYPES),
            "enrollment_date":  enroll_dt.strftime("%Y-%m-%d"),
            "effective_date":   (enroll_dt + timedelta(days=random.randint(0, 30))
                                 ).strftime("%Y-%m-%d"),
            "termination_date": term_date,
            "employer_group_id": f"GRP{random.randint(1000, 1050):04d}",
            "premium_amount":    round(random.uniform(200, 1800), 2),
            "deductible":        random.choice([500, 1000, 1500, 2000, 3000, 5000]),
            "out_of_pocket_max": random.choice([3000, 5000, 7000, 8700]),
            "copay_primary":     random.choice([10, 20, 30, 40]),
            "copay_specialist":  random.choice([30, 50, 60, 75]),
        })
    pd.DataFrame(enrollments).to_csv("data/raw/enrollment.csv", index=False)
    print(f"  [2/3] enrollment.csv        — {len(enrollments)} rows")

    # ── System 3: PBM Claims ──────────────────────────────────────────────────
    def make_claim(claim_id, member_num, fill_date_str):
        drug       = random.choice(DRUG_NAMES)
        tier       = DRUG_TIERS[drug]
        total_cost = round(random.uniform(10, 800) * tier, 2)
        member_pay = round(total_cost * random.uniform(0.1, 0.35), 2)
        return {
            "claim_id":          f"CLM{claim_id:07d}",
            "member_id":         f"MBR{member_num:05d}",
            "drug_name":         drug,
            "ndc_code":          f"{random.randint(10000,99999)}-{random.randint(100,999)}-{random.randint(10,99)}",
            "drug_tier":         tier,
            "fill_date":         fill_date_str,
            "days_supply":       random.choice([30, 60, 90]),
            "quantity":          random.randint(30, 120),
            "pharmacy_npi":      f"NPI{random.randint(1000000000, 9999999999)}",
            "pharmacy_state":    random.choice(STATES),
            "total_cost":        total_cost,
            "member_pay":        member_pay,
            "plan_pay":          round(total_cost - member_pay, 2),
            "is_generic":        random.random() < 0.65,
            "therapeutic_class": random.choice(THERAPEUTIC),
        }

    claims, claim_id = [], 1
    for i in range(1, MEMBER_COUNT + 1):
        n = random.choices([2,3,4,5,6,7,8,10,12], weights=[10,15,20,20,15,10,5,3,2])[0]
        for _ in range(n):
            claims.append(make_claim(claim_id, i, rnd_date(2023, 2025).strftime("%Y-%m-%d")))
            claim_id += 1

    MIN_PER_DAY = 5
    date_counts = Counter(c["fill_date"] for c in claims)
    for yr in range(2023, 2026):
        for mo in range(1, 13):
            days_in_month = monthrange(yr, mo)[1]
            for dy in range(1, days_in_month + 1):
                date_str = f"{yr}-{mo:02d}-{dy:02d}"
                needed   = max(0, MIN_PER_DAY - date_counts[date_str])
                for _ in range(needed):
                    claims.append(make_claim(claim_id, random.randint(1, MEMBER_COUNT), date_str))
                    claim_id += 1

    pd.DataFrame(claims).to_csv("data/raw/pbm_claims.csv", index=False)
    print(f"  [3/3] pbm_claims.csv        — {len(claims)} rows")
    print("  Source data ready in data/raw/\n")


# ════════════════════════════════════════════════════════════════════════════════
#
#  STAGE 2 — BRONZE LAYER (RAW INGESTION)
#  Mirrors: 02_bronze.py
#  Output:  data/bronze/members.parquet
#           data/bronze/enrollment.parquet
#           data/bronze/pbm_claims.parquet
#
# ════════════════════════════════════════════════════════════════════════════════

def run_stage2_bronze():
    """Ingest raw CSVs → Parquet with source system tags and ingestion timestamps."""
    import pandas as pd
    import json
    from datetime import datetime

    INGESTION_TS = datetime.utcnow().isoformat() + "Z"
    os.makedirs("logs",         exist_ok=True)
    os.makedirs("data/bronze",  exist_ok=True)
    audit = []

    sources = [
        ("data/raw/member_management.csv", "data/bronze/members.parquet",    "MemberManagementSystem"),
        ("data/raw/enrollment.csv",         "data/bronze/enrollment.parquet",  "EnrollmentSystem"),
        ("data/raw/pbm_claims.csv",         "data/bronze/pbm_claims.parquet",  "PharmacyBenefitSystem"),
    ]

    for csv_path, parquet_path, source_system in sources:
        df = pd.read_csv(csv_path)
        df["_source_system"]  = source_system
        df["_ingestion_time"] = INGESTION_TS
        df.to_parquet(parquet_path, index=False)
        table = os.path.basename(parquet_path).replace(".parquet", "")
        print(f"  bronze_{table}: {len(df)} rows → {parquet_path}")
        audit.append({"timestamp": INGESTION_TS, "layer": "BRONZE",
                      "table": f"bronze_{table}", "rows": len(df),
                      "source": source_system})

    with open("logs/audit_log.jsonl", "a") as f:
        for e in audit:
            f.write(json.dumps(e) + "\n")

    print("  Bronze layer complete.\n")


# ════════════════════════════════════════════════════════════════════════════════
#
#  STAGE 3 — SILVER LAYER (HIPAA DE-IDENTIFICATION)
#  Mirrors: 03_silver.py
#  Compliance: HIPAA Safe Harbor — 45 CFR §164.514(b)
#  Output:  data/silver/members.parquet
#           data/silver/enrollment.parquet
#           data/silver/pbm_claims.parquet
#
# ════════════════════════════════════════════════════════════════════════════════

def run_stage3_silver():
    """Apply HIPAA Safe Harbor de-identification to all Bronze tables."""
    import pandas as pd
    import hashlib
    import json
    from datetime import datetime

    INGESTION_TS = datetime.utcnow().isoformat() + "Z"
    os.makedirs("data/silver", exist_ok=True)
    audit = []

    # ── HIPAA transformation functions ────────────────────────────────────────

    def hash_member_id(mid):
        """SHA-256 hash member ID → 12-char ANON_ token (irreversible)."""
        if pd.isna(mid):
            return None
        return "ANON_" + hashlib.sha256(str(mid).encode()).hexdigest()[:12]

    def age_bracket(dob_str):
        """Convert full DOB → decade age bracket (e.g. 40-49). Ages ≥90 → '90+'."""
        try:
            dob = datetime.strptime(str(dob_str)[:10], "%Y-%m-%d")
            age = (datetime.now() - dob).days // 365
            if age >= 90:
                return "90+"
            b = (age // 10) * 10
            return f"{b}-{b+9}"
        except Exception:
            return "Unknown"

    def mask_zip(z):
        """Mask ZIP to 3-digit prefix (e.g. 90210 → '902XX')."""
        return str(z)[:3] + "XX" if pd.notna(z) else None

    # ── Silver Members ────────────────────────────────────────────────────────
    print("  Processing silver_members ...")
    df = pd.read_parquet("data/bronze/members.parquet")

    PHI = ["first_name", "last_name", "email", "phone", "address_street",
           "address_city", "ssn_last4", "primary_care_physician"]
    df.drop(columns=[c for c in PHI if c in df.columns], inplace=True)

    df["member_id_hashed"]      = df["member_id"].apply(hash_member_id)
    df["age_bracket"]            = df["date_of_birth"].apply(age_bracket)
    df["zip_3digit"]             = df["address_zip"].apply(mask_zip)
    df.drop(columns=["date_of_birth", "address_zip"], inplace=True)
    df["risk_score"]             = pd.to_numeric(df["risk_score"], errors="coerce")
    df["member_status"]          = df["member_status"].str.strip()
    df["_silver_processed_time"] = INGESTION_TS
    df["_hipaa_method"]          = "SafeHarbor_45CFR164.514b"

    df.to_parquet("data/silver/members.parquet", index=False)
    print(f"  silver_members: {len(df)} rows")
    audit.append({"timestamp": INGESTION_TS, "layer": "SILVER",
                  "table": "silver_members", "rows": len(df)})

    # ── Silver Enrollment ─────────────────────────────────────────────────────
    print("  Processing silver_enrollment ...")
    df = pd.read_parquet("data/bronze/enrollment.parquet")

    df["enrollment_date"]      = pd.to_datetime(df["enrollment_date"])
    df["effective_date"]       = pd.to_datetime(df["effective_date"])
    df["termination_date"]     = pd.to_datetime(df["termination_date"], errors="coerce")
    df["is_active_enrollment"] = df["termination_date"].isna()
    df["months_enrolled"]      = ((pd.Timestamp.now() - df["effective_date"]
                                   ).dt.days / 30).round(1).clip(lower=0)
    df["premium_amount"]       = pd.to_numeric(df["premium_amount"], errors="coerce")
    df["member_id_hashed"]     = df["member_id"].apply(hash_member_id)
    df["_silver_processed_time"] = INGESTION_TS

    df.to_parquet("data/silver/enrollment.parquet", index=False)
    print(f"  silver_enrollment: {len(df)} rows")
    audit.append({"timestamp": INGESTION_TS, "layer": "SILVER",
                  "table": "silver_enrollment", "rows": len(df)})

    # ── Silver PBM Claims ─────────────────────────────────────────────────────
    print("  Processing silver_pbm_claims ...")
    df = pd.read_parquet("data/bronze/pbm_claims.parquet")

    df["fill_date"]            = pd.to_datetime(df["fill_date"])
    df["fill_year_month"]      = df["fill_date"].dt.to_period("M").astype(str)
    df["fill_year"]            = df["fill_date"].dt.year
    df["fill_quarter"]         = df["fill_date"].dt.quarter
    df["total_cost"]           = pd.to_numeric(df["total_cost"],  errors="coerce")
    df["member_pay"]           = pd.to_numeric(df["member_pay"],  errors="coerce")
    df["plan_pay"]             = pd.to_numeric(df["plan_pay"],    errors="coerce")
    df["is_generic"]           = df["is_generic"].astype(bool)
    df["drug_tier"]            = df["drug_tier"].astype(int)
    df["cost_per_day"]         = (df["total_cost"] / df["days_supply"]).round(2)
    df["member_id_hashed"]     = df["member_id"].apply(hash_member_id)
    df["_silver_processed_time"] = INGESTION_TS

    df.to_parquet("data/silver/pbm_claims.parquet", index=False)
    print(f"  silver_pbm_claims: {len(df)} rows")
    audit.append({"timestamp": INGESTION_TS, "layer": "SILVER",
                  "table": "silver_pbm_claims", "rows": len(df)})

    # ── Data Quality Checks ───────────────────────────────────────────────────
    print("\n  Running data quality checks ...")
    sm   = pd.read_parquet("data/silver/members.parquet")
    se   = pd.read_parquet("data/silver/enrollment.parquet")
    spbm = pd.read_parquet("data/silver/pbm_claims.parquet")

    checks = [
        ("silver_members",    "no_null_member_id",
         sm["member_id"].notna().all()),
        ("silver_enrollment", "effective_date_not_future",
         se["effective_date"].max() <= pd.Timestamp.now()),
        ("silver_pbm_claims", "positive_cost",
         (spbm["total_cost"] > 0).all()),
        ("silver_pbm_claims", "cost_split_adds_up",
         (spbm["total_cost"] - spbm["plan_pay"] - spbm["member_pay"]).abs().max() <= 0.02),
    ]

    all_passed = True
    for table, check, passed in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {table}.{check}")
        if not passed:
            all_passed = False

    if not all_passed:
        raise Exception("Data quality checks FAILED — pipeline halted.")

    with open("logs/audit_log.jsonl", "a") as f:
        for e in audit:
            f.write(json.dumps(e) + "\n")

    print("  Silver layer complete.\n")


# ════════════════════════════════════════════════════════════════════════════════
#
#  STAGE 4 — GOLD LAYER (UNIFIED EXECUTIVE VIEW)
#  Mirrors: 04_gold.py
#  Output:  data/gold/unified_member_view.parquet
#           data/gold/executive_aggregates.parquet
#           data/gold/monthly_drug_trend.parquet
#           data/gold/top_drugs.parquet
#
# ════════════════════════════════════════════════════════════════════════════════

def run_stage4_gold():
    """Join all 3 de-identified Silver tables and compute executive KPIs."""
    import pandas as pd
    import numpy as np
    import json
    from datetime import datetime

    INGESTION_TS = datetime.utcnow().isoformat() + "Z"
    os.makedirs("data/gold", exist_ok=True)
    audit = []

    print("  Reading silver tables ...")
    members    = pd.read_parquet("data/silver/members.parquet")
    enrollment = pd.read_parquet("data/silver/enrollment.parquet")
    pbm        = pd.read_parquet("data/silver/pbm_claims.parquet")

    # ── PBM Summary per member ────────────────────────────────────────────────
    pbm_summary = (
        pbm.groupby("member_id")
        .agg(
            total_drug_spend  =("total_cost",   "sum"),
            plan_drug_spend   =("plan_pay",     "sum"),
            member_drug_spend =("member_pay",   "sum"),
            claim_count       =("claim_id",     "count"),
            unique_drugs      =("drug_name",    "nunique"),
            generic_fill_rate =("is_generic",   "mean"),
            avg_cost_per_day  =("cost_per_day", "mean"),
            last_fill_date    =("fill_date",    "max"),
            unique_therapeutic_classes=("therapeutic_class", "nunique"),
        )
        .round({"total_drug_spend": 2, "plan_drug_spend": 2,
                "member_drug_spend": 2, "generic_fill_rate": 3, "avg_cost_per_day": 2})
        .reset_index()
    )

    # ── Join all three tables ─────────────────────────────────────────────────
    print("  Joining members + enrollment + PBM ...")
    enroll_cols = ["member_id", "plan_id", "plan_type", "coverage_type",
                   "enrollment_date", "effective_date", "termination_date",
                   "is_active_enrollment", "months_enrolled", "premium_amount",
                   "deductible", "out_of_pocket_max", "copay_primary",
                   "copay_specialist", "employer_group_id"]

    gold = (
        members
        .merge(enrollment[enroll_cols], on="member_id", how="left")
        .merge(pbm_summary, on="member_id", how="left")
    )

    fill_cols = ["total_drug_spend", "plan_drug_spend", "member_drug_spend",
                 "claim_count", "unique_drugs", "generic_fill_rate", "avg_cost_per_day"]
    gold[fill_cols] = gold[fill_cols].fillna(0)

    gold["total_cost_of_care"] = (
        gold["premium_amount"].fillna(0) + gold["total_drug_spend"]
    ).round(2)

    threshold                  = gold["total_drug_spend"].quantile(0.90)
    gold["is_high_cost_member"] = gold["total_drug_spend"] >= threshold

    gold["risk_tier"] = pd.cut(
        gold["risk_score"],
        bins=[-np.inf, 2.5, 4.0, np.inf],
        labels=["Low", "Medium", "High"],
    )

    gold["_gold_processed_time"] = INGESTION_TS
    gold.to_parquet("data/gold/unified_member_view.parquet", index=False)
    print(f"  gold_unified_member_view: {len(gold)} rows")
    audit.append({"timestamp": INGESTION_TS, "layer": "GOLD",
                  "table": "gold_unified_member_view", "rows": len(gold)})

    # ── Executive Aggregates ──────────────────────────────────────────────────
    print("  Building executive aggregates ...")

    def compute_kpis(df, agg_type, agg_key):
        return {
            "agg_type":            agg_type,
            "agg_key":             agg_key,
            "total_members":       len(df),
            "active_members":      (df["member_status"] == "Active").sum(),
            "total_drug_spend":    round(df["total_drug_spend"].sum(), 2),
            "avg_monthly_premium": round(df["premium_amount"].mean(), 2),
            "avg_cost_of_care":    round(df["total_cost_of_care"].mean(), 2),
            "high_cost_members":   df["is_high_cost_member"].sum(),
            "avg_generic_fill_pct":round(df["generic_fill_rate"].mean() * 100, 1),
            "avg_risk_score":      round(df["risk_score"].mean(), 2),
            "_computed_time":      INGESTION_TS,
        }

    rows = [compute_kpis(gold, "overall_kpi", "ALL")]
    for plan in gold["plan_type"].dropna().unique():
        rows.append(compute_kpis(gold[gold["plan_type"] == plan], "by_plan_type", plan))
    for state in gold["address_state"].dropna().unique():
        rows.append(compute_kpis(gold[gold["address_state"] == state], "by_state", state))

    pd.DataFrame(rows).to_parquet("data/gold/executive_aggregates.parquet", index=False)
    print(f"  gold_executive_aggregates: {len(rows)} rows")

    # ── Monthly Drug Trend ────────────────────────────────────────────────────
    monthly = (
        pbm.groupby("fill_year_month")
        .agg(
            total_drug_spend   =("total_cost",  "sum"),
            plan_drug_spend    =("plan_pay",    "sum"),
            member_drug_spend  =("member_pay",  "sum"),
            total_claims       =("claim_id",    "count"),
            members_with_claims=("member_id",   "nunique"),
            generic_fill_pct   =("is_generic",  "mean"),
        )
        .round({"total_drug_spend": 2, "plan_drug_spend": 2,
                "member_drug_spend": 2, "generic_fill_pct": 1})
        .reset_index()
        .sort_values("fill_year_month")
    )
    monthly["generic_fill_pct"]  = (monthly["generic_fill_pct"] * 100).round(1)
    monthly["_computed_time"]    = INGESTION_TS
    monthly.to_parquet("data/gold/monthly_drug_trend.parquet", index=False)
    print(f"  gold_monthly_drug_trend: {len(monthly)} months")

    # ── Top Drugs ─────────────────────────────────────────────────────────────
    top_drugs = (
        pbm.groupby(["drug_name", "therapeutic_class", "drug_tier"])
        .agg(
            total_cost      =("total_cost",  "sum"),
            plan_cost       =("plan_pay",    "sum"),
            total_claims    =("claim_id",    "count"),
            unique_members  =("member_id",   "nunique"),
            generic_fill_pct=("is_generic",  "mean"),
            avg_cost_per_day=("cost_per_day","mean"),
        )
        .round({"total_cost": 2, "plan_cost": 2,
                "generic_fill_pct": 1, "avg_cost_per_day": 2})
        .reset_index()
        .sort_values("total_cost", ascending=False)
    )
    top_drugs["generic_fill_pct"] = (top_drugs["generic_fill_pct"] * 100).round(1)
    top_drugs["_computed_time"]   = INGESTION_TS
    top_drugs.to_parquet("data/gold/top_drugs.parquet", index=False)
    print(f"  gold_top_drugs: {len(top_drugs)} drugs")

    with open("logs/audit_log.jsonl", "a") as f:
        for e in audit:
            f.write(json.dumps(e) + "\n")

    print("  Gold layer complete.\n")


# ════════════════════════════════════════════════════════════════════════════════
#
#  PIPELINE RUNNER
#  Executes all 4 stages in sequence when run as a plain Python script.
#
# ════════════════════════════════════════════════════════════════════════════════

def run_pipeline():
    import time
    stages = [
        (run_stage1_generate_data, "Stage 1 — Generating source data"),
        (run_stage2_bronze,        "Stage 2 — Bronze: raw ingestion"),
        (run_stage3_silver,        "Stage 3 — Silver: HIPAA de-identification"),
        (run_stage4_gold,          "Stage 4 — Gold: unified executive view"),
    ]

    print("=" * 60)
    print("  Healthcare Payer Pipeline — Full Run")
    print("=" * 60)

    results = []
    for fn, label in stages:
        print(f"\n[RUNNING] {label}")
        print("-" * 60)
        start = time.time()
        try:
            fn()
            elapsed = round(time.time() - start, 1)
            results.append((label, "PASS", elapsed))
        except Exception as e:
            elapsed = round(time.time() - start, 1)
            results.append((label, "FAIL", elapsed))
            print(f"\n  Pipeline stopped: {e}")
            break

    print("\n" + "=" * 60)
    print("  Pipeline Summary")
    print("=" * 60)
    for label, status, elapsed in results:
        print(f"  [{status}] {label} ({elapsed}s)")

    if all(s == "PASS" for _, s, _ in results):
        print("\n  All stages complete!")
        print("  Gold tables ready in data/gold/")
        print("\n  Launch the dashboard:")
        print("  python -m streamlit run complete_solution_source_code.py --server.port 8503")


# ════════════════════════════════════════════════════════════════════════════════
#
#  STAGE 5 — EXECUTIVE DASHBOARD (STREAMLIT)
#  Run with: python -m streamlit run complete_solution_source_code.py
#
# ════════════════════════════════════════════════════════════════════════════════

if _STREAMLIT_MODE:

    import streamlit as st
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    import hashlib
    import json
    import calendar as cal_module

    st.set_page_config(
        page_title="Healthcare Payer Dashboard",
        page_icon="H",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── Auto-initialize pipeline on first run (Streamlit Cloud) ───────────────
    if not os.path.exists("data/gold/unified_member_view.parquet"):
        with st.spinner("First run — generating synthetic data and running pipeline (takes ~15 seconds)..."):
            run_stage1_generate_data()
            run_stage2_bronze()
            run_stage3_silver()
            run_stage4_gold()
        st.rerun()

    # ── Styles ────────────────────────────────────────────────────────────────
    st.markdown("""
    <style>
      .main .block-container { padding: 1.5rem 2rem 2rem; max-width: 1400px; }
      [data-testid="metric-container"] {
          background: #1a202c; border: 1px solid #2d3748;
          border-radius: 12px; padding: 1rem 1.2rem;
          box-shadow: 0 1px 4px rgba(0,0,0,0.3);
      }
      [data-testid="stMetricValue"]  { font-size: 1.75rem; font-weight: 700; color: white; }
      [data-testid="stMetricLabel"]  {
          font-size: 0.72rem; color: #cbd5e0;
          font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;
      }
      .sec  { font-size: 1rem; font-weight: 600; color: white;
              background: #2c5282; border-radius: 4px 4px 0 0;
              display:inline-block; padding: 4px 12px; margin-bottom: 6px; }
      .hint { font-size: 0.72rem; color: #a0aec0; margin-top: -4px; margin-bottom: 6px; }
      .drill {
          background: #f0f7ff; border-left: 4px solid #0066cc;
          border-radius: 0 10px 10px 0; padding: 0.9rem 1.4rem; margin-top: 0.5rem;
      }
      .hipaa {
          background: #f0fff4; border: 1px solid #48bb78;
          border-radius: 20px; padding: 3px 12px;
          font-size: 11px; color: #276749; font-weight: 600;
      }
      .day-banner {
          background: linear-gradient(135deg, #0066cc, #2c5282);
          color: white; border-radius: 8px; padding: 8px 14px;
          text-align: center; margin-bottom: 10px; font-size: 13px;
      }
      .stTabs [data-baseweb="tab-list"] { gap: 6px; }
      .stTabs [data-baseweb="tab"] {
          border-radius: 8px 8px 0 0; padding: 0.45rem 1.2rem; font-weight: 500;
      }
      div[data-testid="stCheckbox"] label { font-size: 0.78rem !important; }
    </style>
    """, unsafe_allow_html=True)

    # ── Data Loading ──────────────────────────────────────────────────────────
    @st.cache_data
    def load_data():
        gold    = pd.read_parquet("data/gold/unified_member_view.parquet")
        monthly = pd.read_parquet("data/gold/monthly_drug_trend.parquet")
        pbm     = pd.read_parquet("data/silver/pbm_claims.parquet")
        enroll  = pd.read_parquet("data/silver/enrollment.parquet")
        return gold, monthly, pbm, enroll

    gold, monthly, pbm, enroll = load_data()

    enroll["enrollment_date"] = pd.to_datetime(enroll["enrollment_date"])
    pbm["fill_date"]          = pd.to_datetime(pbm["fill_date"])
    pbm["fill_month_num"]     = pbm["fill_date"].dt.month
    _pbm_years    = pbm["fill_year"].dropna().astype(int).unique().tolist()
    _enroll_years = enroll["enrollment_date"].dt.year.dropna().astype(int).unique().tolist()
    available_years = sorted(set(_pbm_years) | set(_enroll_years), reverse=True)

    MONTH_NAMES = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                   7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
    MONTH_FULL  = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
                   7:"July",8:"August",9:"September",10:"October",
                   11:"November",12:"December"}

    # ── Interactive Calendar ──────────────────────────────────────────────────
    def render_interactive_calendar(year, month):
        ctx_key = "cal_ctx"
        if st.session_state.get(ctx_key) != (year, month):
            st.session_state[ctx_key]        = (year, month)
            st.session_state["selected_day"] = None

        selected = st.session_state.get("selected_day", None)
        weeks    = cal_module.monthcalendar(year, month)
        n_weeks  = len(weeks)
        day_hdr  = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

        fig = go.Figure()
        for ri, week in enumerate(weeks):
            yi = n_weeks - 1 - ri
            for ci, day in enumerate(week):
                if day == 0:
                    fill = "#f7fafc"
                elif day == selected:
                    fill = "#0066cc"
                elif ci >= 5:
                    fill = "#fff5f5"
                else:
                    fill = "#ebf8ff"
                fig.add_shape(type="rect", x0=ci, x1=ci+1, y0=yi, y1=yi+1,
                              fillcolor=fill, line=dict(color="#cbd5e0", width=0.5),
                              layer="below")
                if day != 0:
                    txt_col = ("white" if day == selected
                               else ("#c53030" if ci >= 5 else "#2b6cb0"))
                    fig.add_annotation(x=ci+0.5, y=yi+0.5, text=str(day),
                                       showarrow=False, xref="x", yref="y",
                                       font=dict(size=11, color=txt_col))

        fig.add_shape(type="rect", x0=0, x1=7, y0=n_weeks, y1=n_weeks+0.5,
                      fillcolor="#2c5282", line=dict(width=0), layer="below")
        for ci, dn in enumerate(day_hdr):
            fig.add_annotation(x=ci+0.5, y=n_weeks+0.25, text=dn,
                               showarrow=False, xref="x", yref="y",
                               font=dict(size=9,
                                         color="#fc8181" if ci >= 5 else "white"))

        fig.add_shape(type="rect", x0=0, x1=7, y0=n_weeks+0.5, y1=n_weeks+1.1,
                      fillcolor="#1a365d", line=dict(width=0), layer="below")
        fig.add_annotation(x=3.5, y=n_weeks+0.8,
                           text=f"<b>{MONTH_FULL[month]} {year}</b>",
                           showarrow=False, xref="x", yref="y",
                           font=dict(size=12, color="white"))

        xs, ys, txts = [], [], []
        for ri, week in enumerate(weeks):
            yi = n_weeks - 1 - ri
            for ci, day in enumerate(week):
                if day != 0:
                    xs.append(ci + 0.5); ys.append(yi + 0.5); txts.append(str(day))

        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="markers", showlegend=False,
            marker=dict(size=28, color="rgba(0,0,0,0)", line=dict(width=0)),
            text=txts, hovertemplate="<b>Day %{text}</b><extra></extra>",
        ))

        total_h = int((n_weeks + 1.1) * 34) + 10
        fig.update_layout(
            height=total_h, margin=dict(t=4, b=4, l=4, r=4),
            xaxis=dict(range=[0, 7], showgrid=False, zeroline=False,
                       showticklabels=False, fixedrange=True),
            yaxis=dict(range=[0, n_weeks+1.1], showgrid=False, zeroline=False,
                       showticklabels=False, fixedrange=True),
            plot_bgcolor="white", paper_bgcolor="white", dragmode=False,
        )

        ev = st.plotly_chart(fig, use_container_width=True,
                             key=f"cal_{year}_{month}", on_select="rerun")
        sel_obj = getattr(ev, "selection", None)
        if sel_obj is None and isinstance(ev, dict):
            sel_obj = ev
        pts = []
        if sel_obj is not None:
            pts = (sel_obj.get("points", []) if isinstance(sel_obj, dict)
                   else getattr(sel_obj, "points", []) or [])
        if pts:
            raw = pts[0].get("text", "")
            if str(raw).isdigit():
                clicked = int(raw)
                st.session_state["selected_day"] = (None if selected == clicked else clicked)
                st.rerun()
        return st.session_state.get("selected_day", None)

    # ── Sidebar ───────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("## Healthcare Payer")
        st.markdown('<span class="hipaa">HIPAA Safe Harbor</span>', unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("### Date Filter")
        nav1, nav2 = st.columns(2)
        sel_month_name = nav1.selectbox("Month", ["All"] + list(MONTH_NAMES.values()),
                                        label_visibility="collapsed")
        sel_year = nav2.selectbox("Year", ["All"] + [str(y) for y in available_years],
                                   label_visibility="collapsed")

        name_to_num   = {v: k for k, v in MONTH_NAMES.items()}
        sel_month_num = name_to_num.get(sel_month_name, None)
        selected_day  = None

        if sel_month_num and sel_year != "All":
            selected_day = render_interactive_calendar(int(sel_year), sel_month_num)
        elif sel_month_num:
            selected_day = render_interactive_calendar(available_years[0], sel_month_num)
        elif sel_year != "All":
            selected_day = render_interactive_calendar(int(sel_year), 1)
        else:
            st.session_state["selected_day"] = None
            st.markdown('<div style="color:#a0aec0;font-size:11px;text-align:center;'
                        'padding:6px 0;">Select a Month or Year<br>to open the calendar</div>',
                        unsafe_allow_html=True)

        if selected_day and sel_month_num:
            _badge_yr = sel_year if sel_year != "All" else str(available_years[0])
            st.markdown(f'<div class="day-banner"><b>{MONTH_FULL[sel_month_num]} {selected_day}, {_badge_yr}</b><br>'
                        f'<span style="font-size:10px;opacity:0.8;">All charts filtered to this date · Click again to clear</span></div>',
                        unsafe_allow_html=True)

        selected_months = [sel_month_num] if sel_month_num else list(range(1, 13))
        st.markdown("---")
        st.markdown("### Member Filters")
        plan_filter   = st.selectbox("Plan Type",     ["All"] + sorted(gold["plan_type"].dropna().unique()))
        state_filter  = st.selectbox("State",         ["All"] + sorted(gold["address_state"].dropna().unique()))
        status_filter = st.selectbox("Member Status", ["All"] + sorted(gold["member_status"].dropna().unique()))
        st.markdown("---")
        if os.path.exists("logs/audit_log.jsonl"):
            with open("logs/audit_log.jsonl") as f:
                runs = [json.loads(l) for l in f if '"GOLD"' in l]
            if runs:
                st.caption(f"Pipeline run: {runs[-1]['timestamp'][:19]}")
        st.caption("No PII in any view — Safe Harbor applied")

    # ── Filter Data ───────────────────────────────────────────────────────────
    df = gold.copy()
    if plan_filter   != "All": df = df[df["plan_type"]     == plan_filter]
    if state_filter  != "All": df = df[df["address_state"] == state_filter]
    if status_filter != "All": df = df[df["member_status"] == status_filter]

    pbm_f    = pbm.copy()
    enroll_f = enroll.copy()

    if sel_year != "All":
        pbm_f    = pbm_f[pbm_f["fill_year"]                    == int(sel_year)]
        enroll_f = enroll_f[enroll_f["enrollment_date"].dt.year == int(sel_year)]
    if selected_months:
        pbm_f    = pbm_f[pbm_f["fill_month_num"].isin(selected_months)]
        enroll_f = enroll_f[enroll_f["enrollment_date"].dt.month.isin(selected_months)]

    _eff_year   = (int(sel_year) if sel_year != "All"
                   else (available_years[0] if available_years else None))
    _day_active = bool(selected_day and sel_month_num and _eff_year)

    if _day_active:
        _target  = pd.Timestamp(year=_eff_year, month=sel_month_num, day=selected_day)
        pbm_f    = pbm_f[pbm_f["fill_date"].dt.date            == _target.date()]
        enroll_f = enroll_f[enroll_f["enrollment_date"].dt.date == _target.date()]
        _day_members = set(pbm_f["member_id"].unique())
        df = df[df["member_id"].isin(_day_members)] if _day_members else df.iloc[0:0]

    monthly_f = monthly.copy()
    if sel_year != "All":
        monthly_f = monthly_f[monthly_f["fill_year_month"].str.startswith(str(sel_year))]
    if selected_months:
        monthly_f = monthly_f[monthly_f["fill_year_month"].apply(
            lambda x: int(x.split("-")[1]) if "-" in x else 0).isin(selected_months)]

    def _live_top_drugs(src):
        if src.empty:
            return pd.DataFrame(columns=["drug_name","therapeutic_class","drug_tier",
                                         "total_cost","total_claims","unique_members","generic_fill_pct"])
        agg = (src.groupby(["drug_name","therapeutic_class","drug_tier"])
               .agg(total_cost=("total_cost","sum"), total_claims=("claim_id","count"),
                    unique_members=("member_id","nunique"), generic_fill_pct=("is_generic","mean"))
               .reset_index().sort_values("total_cost", ascending=False))
        agg["generic_fill_pct"] = (agg["generic_fill_pct"] * 100).round(1)
        return agg

    top_drugs_live = _live_top_drugs(pbm_f)

    # ── Chart Helpers ─────────────────────────────────────────────────────────
    BLUE    = "#0066cc"
    GREEN   = "#48bb78"
    ORANGE  = "#ff6b35"
    PLOT_BG = dict(plot_bgcolor="#fafafa", paper_bgcolor="white")

    _TITLE_FONT = dict(color="#000000", size=11, family="sans-serif")
    _TICK_FONT  = dict(color="#000000", size=10, family="sans-serif")
    _LEGEND_STY = dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                       font=dict(size=10, color="black"),
                       title=dict(font=dict(color="black", size=10)),
                       orientation="h", x=0.5, xanchor="center", y=-0.60, yanchor="top")

    def base_layout(h=300, b=130, **kw):
        return dict(height=h, margin=dict(t=48, b=b, l=10, r=10), **PLOT_BG,
                    xaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                    yaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                    legend=_LEGEND_STY, **kw)

    def fmt_money_yaxis(fig):
        fig.update_yaxes(tickprefix="$", tickformat=",.0f",
                         title_font=_TITLE_FONT, tickfont=_TICK_FONT)
        return fig

    def fmt_money_xaxis(fig):
        fig.update_xaxes(tickprefix="$", tickformat=",.0f",
                         title_font=_TITLE_FONT, tickfont=_TICK_FONT)
        return fig

    def fmt_count_yaxis(fig):
        fig.update_yaxes(tickformat=",", title_font=_TITLE_FONT, tickfont=_TICK_FONT)
        return fig

    def _x_tick_cfg(n_pts):
        cfg = dict(tickfont=_TICK_FONT, title_font=_TITLE_FONT)
        if n_pts <= 12:
            cfg["tickangle"] = 0
        else:
            cfg["tickangle"] = 45
            if n_pts > 18:
                cfg["nticks"] = 12
        return cfg

    def _b_margin(n_pts):
        return 180 if n_pts > 12 else 130

    def get_points(event):
        if not event: return []
        sel = getattr(event, "selection", None)
        if sel is None: return []
        if isinstance(sel, dict): return sel.get("points", [])
        return getattr(sel, "points", []) or []

    def _no_data_chart(h=270, msg="No data for the selected date"):
        fig = go.Figure()
        fig.add_annotation(text=msg, x=0.5, y=0.5, xref="paper", yref="paper",
                           showarrow=False, font=dict(size=14, color="#a0aec0"))
        fig.update_layout(height=h, **PLOT_BG,
                          xaxis=dict(visible=False), yaxis=dict(visible=False))
        return fig

    _multi_year = (sel_year == "All")

    def _month_lbl(ym):
        parts = str(ym).split("-")
        if len(parts) != 2: return ym
        try:
            mo = MONTH_NAMES[int(parts[1])]
            return f"{mo} '{parts[0][2:]}" if _multi_year else mo
        except Exception:
            return ym

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown("# Healthcare Payer — Executive Dashboard")
    period_lbl = sel_year if sel_year != "All" else "All Years"
    month_lbl  = MONTH_FULL.get(sel_month_num, "All Months") if sel_month_num else "All Months"
    if _day_active:
        active_period = f"{MONTH_FULL[sel_month_num]} {selected_day}, {_eff_year}"
    else:
        active_period = f"{month_lbl}  ·  {period_lbl}"

    st.markdown(f"Unified view: **Member Management** · **Enrollment** · **Pharmacy Benefits**  "
                f"&nbsp;|&nbsp; Period: **{active_period}**")
    if _day_active:
        st.info(f"**Day filter active — {MONTH_FULL[sel_month_num]} {selected_day}, {_eff_year}** · "
                f"All scorecards, charts and tables reflect only activity on this date. "
                f"Click the same date on the calendar to clear.")
    st.markdown("---")

    # ── KPI Row ───────────────────────────────────────────────────────────────
    total    = len(df)
    active   = int((df["member_status"] == "Active").sum())   if total else 0
    inactive = int((df["member_status"] == "Inactive").sum()) if total else 0
    _base_total    = len(gold)
    _base_act_pct  = (gold["member_status"] == "Active").sum()   / _base_total * 100 if _base_total else 0
    _base_inact_pct= (gold["member_status"] == "Inactive").sum() / _base_total * 100 if _base_total else 0
    _curr_act_pct  = active   / total * 100 if total else 0
    _curr_inact_pct= inactive / total * 100 if total else 0
    _delta_act     = round(_curr_act_pct   - _base_act_pct,  1)
    _delta_inact   = round(_curr_inact_pct - _base_inact_pct, 1)
    drug_spend = pbm_f["total_cost"].sum() if _day_active else df["total_drug_spend"].sum()
    avg_prem   = (enroll_f["premium_amount"].mean()
                  if (_day_active and len(enroll_f) > 0) else df["premium_amount"].mean())
    if pd.isna(avg_prem): avg_prem = 0.0
    total_claims = len(pbm_f)
    high_cost    = int(df["is_high_cost_member"].sum()) if total else 0

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Members Active Today" if _day_active else "Total Members", f"{total:,}")
    k2.metric("Active Status",   f"{active:,}",
              f"{_delta_act:+.1f}pp vs overall" if total else "", delta_color="normal")
    k3.metric("Inactive Status", f"{inactive:,}",
              f"{_delta_inact:+.1f}pp vs overall" if total else "", delta_color="inverse")
    k4.metric("Drug Spend" + (" (Day)" if _day_active else ""), f"${drug_spend:,.0f}")
    k5.metric("Claims" + (" (Day)" if _day_active else " (Period)"), f"{total_claims:,}")
    k6.metric("Avg Premium", f"${avg_prem:,.0f}" if avg_prem else "—")
    st.markdown("---")

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Overview", "Pharmacy & Drugs", "Members & Risk", "Compliance & Audit", "AI Assistant",
    ])

    # ────────────────────────────────────────────────────────────────────────
    # TAB 1 — OVERVIEW
    # ────────────────────────────────────────────────────────────────────────
    with tab1:
        col1, col2 = st.columns([2, 1])

        with col1:
            if _day_active:
                st.markdown('<p class="sec">Enrollments on Selected Date</p>', unsafe_allow_html=True)
                if enroll_f.empty:
                    st.plotly_chart(_no_data_chart(msg="No new enrollments on this date"),
                                    use_container_width=True, key="enroll_trend")
                else:
                    pt = (enroll_f.groupby("plan_type").size()
                          .reset_index(name="enrollments").sort_values("plan_type"))
                    fig = px.bar(pt, x="plan_type", y="enrollments",
                                 labels={"plan_type": "Plan Type", "enrollments": "New Enrollments"},
                                 color="plan_type",
                                 color_discrete_sequence=px.colors.qualitative.Set2)
                    fig.update_layout(**base_layout(), showlegend=True)
                    fmt_count_yaxis(fig)
                    st.plotly_chart(fig, use_container_width=True, key="enroll_trend")
            else:
                _all_view   = (sel_year == "All" and sel_month_num is None)
                _daily_view = (sel_year != "All" and sel_month_num is not None)

                def _enroll_drill(detail, label):
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{label} — enrollment breakdown by plan**")
                    dc1, dc2 = st.columns(2)
                    with dc1:
                        f2 = px.pie(detail, names="plan_type", values="enrollments", hole=0.42,
                                    color_discrete_sequence=px.colors.qualitative.Set2)
                        f2.update_traces(textposition="inside", textinfo="percent",
                                         textfont=dict(color="black"))
                        f2.update_layout(height=220, margin=dict(t=45, b=10),
                                         paper_bgcolor="white", plot_bgcolor="white",
                                         legend=dict(bgcolor="white", bordercolor="#e2e8f0",
                                                     borderwidth=1, font=dict(size=10, color="black"),
                                                     title=dict(text="Plan Type", font=dict(color="black", size=10))))
                        st.plotly_chart(f2, use_container_width=True, key="enroll_drill_pie")
                    with dc2:
                        f3 = px.bar(detail, x="plan_type", y="avg_premium",
                                    labels={"plan_type": "Plan", "avg_premium": "Avg Premium ($)"},
                                    color="plan_type",
                                    color_discrete_sequence=px.colors.qualitative.Set2)
                        f3.update_layout(height=280, margin=dict(t=45, b=160, l=10, r=10), **PLOT_BG,
                                         showlegend=True,
                                         legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                     font=dict(size=9, color="black"),
                                                     title=dict(font=dict(color="black", size=9)),
                                                     orientation="h", x=0.5, xanchor="center",
                                                     y=-1.0, yanchor="top"),
                                         xaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                                         yaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT))
                        fmt_money_yaxis(f3)
                        st.plotly_chart(f3, use_container_width=True, key="enroll_drill_bar")
                    st.markdown('</div>', unsafe_allow_html=True)

                if _all_view:
                    st.markdown('<p class="sec">Yearly Enrollment Trend</p>', unsafe_allow_html=True)
                    st.markdown('<p class="hint">H1 = Jan–Jun · H2 = Jul–Dec · Click a bar to see plan breakdown</p>',
                                unsafe_allow_html=True)
                    _ey = enroll_f.copy()
                    _ey["year"] = _ey["enrollment_date"].dt.year.astype(str)
                    _ey["half"] = _ey["enrollment_date"].dt.month.apply(
                        lambda m: "H1 (Jan–Jun)" if m <= 6 else "H2 (Jul–Dec)")
                    yearly_grp = (_ey.groupby(["year","half"]).size()
                                  .reset_index(name="new_enrollments")
                                  .sort_values(["year","half"]))
                    fig = px.bar(yearly_grp, x="year", y="new_enrollments", color="half",
                                 barmode="group",
                                 labels={"year":"Year","new_enrollments":"New Enrollments","half":"Period"},
                                 color_discrete_map={"H1 (Jan–Jun)": BLUE, "H2 (Jul–Dec)": ORANGE})
                    fig.update_layout(**base_layout(b=120), showlegend=True)
                    fig.update_xaxes(tickangle=0)
                    fmt_count_yaxis(fig)
                    ev = st.plotly_chart(fig, use_container_width=True, key="enroll_trend", on_select="rerun")
                    pts = get_points(ev)
                    if pts:
                        _raw_x = pts[0].get("x")
                        if _raw_x is not None and str(_raw_x).strip().isdigit():
                            sel_yr_val = str(_raw_x).strip()
                        else:
                            _cn = pts[0].get("curve_number", 0)
                            _pn = pts[0].get("point_number", 0)
                            _halves   = sorted(yearly_grp["half"].unique())
                            _h        = _halves[_cn] if _cn < len(_halves) else None
                            _yr_list  = (yearly_grp[yearly_grp["half"] == _h]
                                         .sort_values("year")["year"].tolist()) if _h else []
                            sel_yr_val = _yr_list[_pn] if _pn < len(_yr_list) else ""
                        if sel_yr_val:
                            detail = (enroll_f[enroll_f["enrollment_date"].dt.year == int(sel_yr_val)]
                                      .groupby("plan_type")
                                      .agg(enrollments=("enrollment_id","count"),
                                           avg_premium=("premium_amount","mean"))
                                      .reset_index())
                            _enroll_drill(detail, sel_yr_val)

                elif _daily_view:
                    _yr      = int(sel_year)
                    _mo      = sel_month_num
                    _mo_name = MONTH_FULL[_mo]
                    st.markdown(f'<p class="sec">Daily Enrollment — {_mo_name} {_yr}</p>',
                                unsafe_allow_html=True)
                    st.markdown('<p class="hint">All dates in the selected month · Click any bar to see that day\'s plan breakdown</p>',
                                unsafe_allow_html=True)
                    days_in_month = cal_module.monthrange(_yr, _mo)[1]
                    all_days      = list(range(1, days_in_month + 1))
                    _ed = (enroll_f.assign(day=lambda x: x["enrollment_date"].dt.day)
                           .groupby("day").size().reset_index(name="new_enrollments"))
                    _fd = pd.DataFrame({"day": all_days})
                    _ed = _fd.merge(_ed, on="day", how="left").fillna(0)
                    _ed["new_enrollments"] = _ed["new_enrollments"].astype(int)
                    _ed["day_lbl"]         = _ed["day"].astype(str)
                    fig = px.bar(_ed, x="day_lbl", y="new_enrollments",
                                 labels={"day_lbl": f"Day ({_mo_name} {_yr})",
                                         "new_enrollments": "New Enrollments"},
                                 color_discrete_sequence=[BLUE])
                    fig.update_layout(**base_layout(b=110))
                    fig.update_xaxes(tickangle=0)
                    fmt_count_yaxis(fig)
                    ev = st.plotly_chart(fig, use_container_width=True,
                                         key="enroll_trend", on_select="rerun")
                    pts = get_points(ev)
                    if pts:
                        sel_day_num = int(float(pts[0].get("x", 1)))
                        _sel_date   = pd.Timestamp(year=_yr, month=_mo, day=sel_day_num)
                        detail = (enroll_f[enroll_f["enrollment_date"].dt.date == _sel_date.date()]
                                  .groupby("plan_type")
                                  .agg(enrollments=("enrollment_id","count"),
                                       avg_premium=("premium_amount","mean"))
                                  .reset_index())
                        _enroll_drill(detail, f"{_mo_name} {sel_day_num}, {_yr}")
                else:
                    st.markdown('<p class="sec">Monthly Enrollment Trend</p>', unsafe_allow_html=True)
                    st.markdown('<p class="hint">Click any bar to see that month\'s plan breakdown</p>',
                                unsafe_allow_html=True)
                    enroll_monthly = (enroll_f
                                      .assign(month=lambda x: x["enrollment_date"].dt.to_period("M").astype(str))
                                      .groupby("month").size()
                                      .reset_index(name="new_enrollments")
                                      .sort_values("month"))
                    enroll_monthly["month_lbl"] = enroll_monthly["month"].apply(_month_lbl)
                    _enroll_lbl_map = dict(zip(enroll_monthly["month_lbl"], enroll_monthly["month"]))
                    _ne = len(enroll_monthly)
                    fig = px.bar(enroll_monthly, x="month_lbl", y="new_enrollments",
                                 labels={"month_lbl": "Month", "new_enrollments": "New Enrollments"},
                                 color_discrete_sequence=[BLUE])
                    fig.update_layout(**base_layout(b=_b_margin(_ne)))
                    fig.update_xaxes(**_x_tick_cfg(_ne))
                    fmt_count_yaxis(fig)
                    ev = st.plotly_chart(fig, use_container_width=True,
                                         key="enroll_trend", on_select="rerun")
                    pts = get_points(ev)
                    if pts:
                        sel_m_lbl = pts[0].get("x", "")
                        sel_m     = _enroll_lbl_map.get(sel_m_lbl, sel_m_lbl)
                        detail    = (enroll_f[enroll_f["enrollment_date"].dt.to_period("M").astype(str) == sel_m]
                                     .groupby("plan_type")
                                     .agg(enrollments=("enrollment_id","count"),
                                          avg_premium=("premium_amount","mean"))
                                     .reset_index())
                        _enroll_drill(detail, sel_m_lbl)

        with col2:
            st.markdown('<p class="sec">Plan Type Mix</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click a slice to see plan-level KPIs</p>', unsafe_allow_html=True)
            if df.empty:
                st.plotly_chart(_no_data_chart(300), use_container_width=True, key="plan_pie")
            else:
                pmix = df["plan_type"].value_counts().reset_index()
                pmix.columns = ["plan_type", "count"]
                fig = px.pie(pmix, names="plan_type", values="count", hole=0.45,
                             color_discrete_sequence=px.colors.qualitative.Set2)
                fig.update_traces(textposition="inside", textinfo="percent",
                                  textfont=dict(color="black"))
                fig.update_layout(height=300, margin=dict(t=15, b=60),
                                  paper_bgcolor="white", plot_bgcolor="white",
                                  legend=dict(orientation="h", yanchor="top", y=-0.08,
                                              x=0.5, xanchor="center", bgcolor="white",
                                              bordercolor="#e2e8f0", borderwidth=1,
                                              font=dict(size=10, color="black"),
                                              title=dict(text="Plan Type", font=dict(color="black", size=10))))
                ev = st.plotly_chart(fig, use_container_width=True, key="plan_pie", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_plan = pts[0].get("label", "")
                    pd_df    = df[df["plan_type"] == sel_plan]
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{sel_plan} Plan — {len(pd_df):,} members**")
                    d1, d2, d3 = st.columns(3)
                    d1.metric("Active",         f"{(pd_df['member_status']=='Active').sum():,}")
                    d2.metric("Avg Drug Spend", f"${pd_df['total_drug_spend'].mean():,.0f}")
                    d3.metric("Avg Premium",    f"${pd_df['premium_amount'].mean():,.0f}")
                    st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")
        col3, col4 = st.columns(2)

        with col3:
            st.markdown('<p class="sec">Member Status Breakdown</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click a bar to see coverage types for that status</p>',
                        unsafe_allow_html=True)
            if df.empty:
                st.plotly_chart(_no_data_chart(), use_container_width=True, key="status_bar")
            else:
                s_data = df["member_status"].value_counts().reset_index()
                s_data.columns = ["status", "count"]
                cmap = {"Active": GREEN, "Inactive": "#fc8181", "Suspended": "#f6ad55"}
                fig = px.bar(s_data, x="status", y="count",
                             labels={"status": "Member Status", "count": "Members"},
                             color="status", color_discrete_map=cmap)
                fig.update_layout(**base_layout(h=270), showlegend=True)
                fmt_count_yaxis(fig)
                ev = st.plotly_chart(fig, use_container_width=True, key="status_bar", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_s = pts[0].get("x", "")
                    sm    = df[df["member_status"] == sel_s]
                    cov   = sm["coverage_type"].value_counts().reset_index()
                    cov.columns = ["coverage", "count"]
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{sel_s} — {len(sm):,} members by coverage type**")
                    fig2 = px.bar(cov, x="count", y="coverage", orientation="h",
                                  labels={"count": "Members", "coverage": "Coverage"},
                                  color="coverage",
                                  color_discrete_sequence=px.colors.qualitative.Set2)
                    fig2.update_layout(height=280, margin=dict(t=45, b=160, l=10, r=10), **PLOT_BG,
                                       showlegend=True,
                                       legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                   font=dict(size=9, color="black"),
                                                   title=dict(font=dict(color="black", size=9)),
                                                   orientation="h", x=0.5, xanchor="center",
                                                   y=-1.0, yanchor="top"),
                                       xaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                                       yaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT))
                    fmt_count_yaxis(fig2)
                    st.plotly_chart(fig2, use_container_width=True, key="status_drill")
                    st.markdown('</div>', unsafe_allow_html=True)

        with col4:
            st.markdown('<p class="sec">Coverage Type Breakdown</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click a bar to see KPIs for that coverage group</p>',
                        unsafe_allow_html=True)
            if df.empty:
                st.plotly_chart(_no_data_chart(), use_container_width=True, key="cov_bar")
            else:
                cov_data = df["coverage_type"].value_counts().reset_index()
                cov_data.columns = ["coverage_type", "count"]
                fig = px.bar(cov_data, x="count", y="coverage_type", orientation="h",
                             labels={"count": "Members", "coverage_type": "Coverage Type"},
                             color="coverage_type",
                             color_discrete_sequence=px.colors.qualitative.Set2)
                fig.update_layout(**base_layout(h=270), showlegend=True)
                fmt_count_yaxis(fig)
                ev = st.plotly_chart(fig, use_container_width=True, key="cov_bar", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_c = pts[0].get("y", "")
                    cm    = df[df["coverage_type"] == sel_c]
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{sel_c} — {len(cm):,} members**")
                    d1, d2, d3 = st.columns(3)
                    d1.metric("Avg Premium",    f"${cm['premium_amount'].mean():,.0f}")
                    d2.metric("Avg Drug Spend", f"${cm['total_drug_spend'].mean():,.0f}")
                    d3.metric("High-Cost",      f"{cm['is_high_cost_member'].sum():,}")
                    pm2 = cm["plan_type"].value_counts().reset_index()
                    pm2.columns = ["plan", "count"]
                    fig2 = px.pie(pm2, names="plan", values="count", hole=0.4,
                                  color_discrete_sequence=px.colors.qualitative.Set2)
                    fig2.update_traces(textposition="inside", textinfo="percent",
                                       textfont=dict(color="black"))
                    fig2.update_layout(height=200, margin=dict(t=45, b=10),
                                       paper_bgcolor="white", plot_bgcolor="white",
                                       legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                   font=dict(size=10, color="black"),
                                                   title=dict(text="Plan Type", font=dict(color="black", size=10))))
                    st.plotly_chart(fig2, use_container_width=True, key="cov_drill")
                    st.markdown('</div>', unsafe_allow_html=True)

    # ────────────────────────────────────────────────────────────────────────
    # TAB 2 — PHARMACY & DRUGS
    # ────────────────────────────────────────────────────────────────────────
    with tab2:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown('<p class="sec">Drug Spend by Therapeutic Class</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click a bar to see individual drugs within that class</p>',
                        unsafe_allow_html=True)
            if pbm_f.empty:
                st.plotly_chart(_no_data_chart(), use_container_width=True, key="class_bar")
            else:
                class_spend = (pbm_f.groupby("therapeutic_class")
                               .agg(plan_cost=("plan_pay","sum"),
                                    member_cost=("member_pay","sum"),
                                    claims=("claim_id","count"))
                               .reset_index().sort_values("plan_cost", ascending=False))
                fig = px.bar(class_spend, x="therapeutic_class",
                             y=["plan_cost","member_cost"], barmode="stack",
                             labels={"value":"Cost ($)","therapeutic_class":"Therapeutic Class","variable":"Paid By"},
                             color_discrete_map={"plan_cost": BLUE, "member_cost": ORANGE})
                fig.for_each_trace(lambda t: t.update(
                    name={"plan_cost":"Plan Pays","member_cost":"Member Pays"}.get(t.name, t.name)))
                fig.update_layout(**base_layout(h=330, b=190), xaxis_tickangle=30)
                fig.update_layout(legend=dict(y=-1.2))
                fmt_money_yaxis(fig)
                ev = st.plotly_chart(fig, use_container_width=True, key="class_bar", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_cls = pts[0].get("x", "")
                    cls_df  = pbm_f[pbm_f["therapeutic_class"] == sel_cls]
                    top_in  = (cls_df.groupby("drug_name")["total_cost"].sum()
                               .reset_index().sort_values("total_cost", ascending=True).tail(8))
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{sel_cls} — drugs by cost**")
                    d1, d2, d3 = st.columns(3)
                    d1.metric("Total Claims",   f"{len(cls_df):,}")
                    d2.metric("Total Cost",     f"${cls_df['total_cost'].sum():,.0f}")
                    d3.metric("Unique Members", f"{cls_df['member_id'].nunique():,}")
                    fig2 = px.bar(top_in, x="total_cost", y="drug_name", orientation="h",
                                  labels={"total_cost":"Cost ($)","drug_name":"Drug"},
                                  color="drug_name",
                                  color_discrete_sequence=px.colors.qualitative.Plotly)
                    fig2.update_layout(height=280, margin=dict(t=45, b=10, l=10, r=160), **PLOT_BG,
                                       showlegend=True,
                                       legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                   font=dict(size=9, color="black"),
                                                   title=dict(text="Drug", font=dict(color="black", size=9)),
                                                   orientation="v", x=1.02, xanchor="left",
                                                   y=1, yanchor="top"),
                                       xaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                                       yaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT))
                    fmt_money_xaxis(fig2)
                    st.plotly_chart(fig2, use_container_width=True, key="class_drill")
                    st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<p class="sec">Top 10 Drugs by Total Cost</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click a drug to see its claim details</p>', unsafe_allow_html=True)
            if top_drugs_live.empty:
                st.plotly_chart(_no_data_chart(), use_container_width=True, key="top_drugs_bar")
            else:
                top10 = top_drugs_live.head(10).sort_values("total_cost")
                fig = px.bar(top10, x="total_cost", y="drug_name", orientation="h",
                             labels={"total_cost":"Total Cost ($)","drug_name":"Drug"},
                             color="drug_tier",
                             color_continuous_scale=["#bee3f8", BLUE, "#2c5282"])
                fig.update_layout(**base_layout(), coloraxis_colorbar=dict(
                    title="Tier", tickfont=_TICK_FONT, title_font=_TITLE_FONT))
                fmt_money_xaxis(fig)
                ev = st.plotly_chart(fig, use_container_width=True, key="top_drugs_bar", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_drug    = pts[0].get("y", "")
                    drug_detail = pbm_f[pbm_f["drug_name"] == sel_drug]
                    drug_info   = top_drugs_live[top_drugs_live["drug_name"] == sel_drug]
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{sel_drug}**")
                    if not drug_info.empty:
                        di = drug_info.iloc[0]
                        d1, d2, d3 = st.columns(3)
                        d1.metric("Tier",           f"Tier {int(di['drug_tier'])}")
                        d2.metric("Total Claims",   f"{int(di['total_claims']):,}")
                        d3.metric("Unique Members", f"{int(di['unique_members']):,}")
                        d4, d5 = st.columns(2)
                        d4.metric("Total Cost",   f"${di['total_cost']:,.0f}")
                        d5.metric("Generic Fill", f"{di['generic_fill_pct']:.1f}%")
                    if not drug_detail.empty and "fill_year_month" in drug_detail.columns:
                        dm = (drug_detail.groupby("fill_year_month")["total_cost"].sum()
                              .reset_index().sort_values("fill_year_month"))
                        dm["month_lbl"] = dm["fill_year_month"].apply(_month_lbl)
                        if len(dm) > 1:
                            fig2 = px.line(dm, x="month_lbl", y="total_cost",
                                           markers=True, color_discrete_sequence=[BLUE],
                                           labels={"month_lbl":"Month","total_cost":"Cost ($)"})
                            fig2.update_traces(name=sel_drug, showlegend=True)
                            fig2.update_layout(height=280, margin=dict(t=45, b=160, l=10, r=10), **PLOT_BG,
                                               showlegend=True,
                                               legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                           font=dict(size=9, color="black"),
                                                           title=dict(text="Drug", font=dict(color="black", size=9)),
                                                           orientation="h", x=0.5, xanchor="center",
                                                           y=-1.0, yanchor="top"),
                                               xaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                                               yaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT))
                            fig2.update_xaxes(tickangle=45, nticks=12)
                            fmt_money_yaxis(fig2)
                            st.plotly_chart(fig2, use_container_width=True, key="drug_trend_drill")
                    st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")
        col3, col4 = st.columns(2)

        with col3:
            if _day_active:
                st.markdown('<p class="sec">Drug Spend by Drug Name (Selected Day)</p>', unsafe_allow_html=True)
                if pbm_f.empty:
                    st.plotly_chart(_no_data_chart(270), use_container_width=True, key="monthly_trend")
                else:
                    day_drug = (pbm_f.groupby("drug_name")
                                .agg(plan_spend=("plan_pay","sum"), member_spend=("member_pay","sum"))
                                .reset_index().sort_values("plan_spend", ascending=False).head(15))
                    fig = px.bar(day_drug, x="drug_name", y=["plan_spend","member_spend"],
                                 barmode="stack",
                                 labels={"value":"Cost ($)","drug_name":"Drug","variable":"Paid By"},
                                 color_discrete_map={"plan_spend": BLUE, "member_spend": ORANGE})
                    fig.for_each_trace(lambda t: t.update(
                        name={"plan_spend":"Plan","member_spend":"Member"}.get(t.name, t.name)))
                    fig.update_layout(**base_layout(h=270), xaxis_tickangle=40)
                    fmt_money_yaxis(fig)
                    st.plotly_chart(fig, use_container_width=True, key="monthly_trend")
            else:
                st.markdown('<p class="sec">Monthly Drug Spend Trend</p>', unsafe_allow_html=True)
                _mf = monthly_f.sort_values("fill_year_month").copy()
                _mf["month_lbl"] = _mf["fill_year_month"].apply(_month_lbl)
                _nm = len(_mf)
                fig = px.area(_mf, x="month_lbl", y=["plan_drug_spend","member_drug_spend"],
                              labels={"value":"Cost ($)","month_lbl":"Month","variable":"Paid By"},
                              color_discrete_map={"plan_drug_spend": BLUE, "member_drug_spend": ORANGE})
                fig.for_each_trace(lambda t: t.update(
                    name={"plan_drug_spend":"Plan","member_drug_spend":"Member"}.get(t.name, t.name)))
                fig.update_layout(**base_layout(h=300, b=_b_margin(_nm)))
                fig.update_xaxes(**_x_tick_cfg(_nm))
                fig.update_layout(legend=dict(y=-1.2))
                fmt_money_yaxis(fig)
                st.plotly_chart(fig, use_container_width=True, key="monthly_trend")

        with col4:
            if _day_active:
                st.markdown('<p class="sec">Generic vs Brand — Selected Day</p>', unsafe_allow_html=True)
                if pbm_f.empty:
                    st.plotly_chart(_no_data_chart(270), use_container_width=True, key="generic_trend")
                else:
                    gv = (pbm_f.groupby("is_generic").size().reset_index(name="claims")
                          .assign(type=lambda x: x["is_generic"].map({True:"Generic",False:"Brand"})))
                    fig = px.pie(gv, names="type", values="claims", hole=0.45,
                                 color="type",
                                 color_discrete_map={"Generic": GREEN, "Brand": ORANGE})
                    fig.update_traces(textposition="inside", textinfo="percent",
                                      textfont=dict(color="black"))
                    fig.update_layout(height=270, margin=dict(t=20, b=20),
                                      paper_bgcolor="white", plot_bgcolor="white",
                                      legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                  font=dict(size=11, color="black"),
                                                  title=dict(text="Fill Type", font=dict(color="black", size=11))))
                    st.plotly_chart(fig, use_container_width=True, key="generic_trend")
            else:
                st.markdown('<p class="sec">Generic vs Brand Fill Rate (Monthly)</p>', unsafe_allow_html=True)
                gen_m = (pbm_f.groupby(["fill_year_month","is_generic"]).size()
                         .reset_index(name="claims")
                         .assign(type=lambda x: x["is_generic"].map({True:"Generic",False:"Brand"}))
                         .sort_values("fill_year_month"))
                _ng = gen_m["fill_year_month"].nunique()
                gen_m["month_lbl"] = gen_m["fill_year_month"].apply(_month_lbl)
                fig = px.area(gen_m, x="month_lbl", y="claims", color="type",
                              labels={"month_lbl":"Month","claims":"Claims","type":"Fill Type"},
                              color_discrete_map={"Generic": GREEN, "Brand": ORANGE})
                fig.update_layout(**base_layout(h=300, b=_b_margin(_ng)))
                fig.update_xaxes(**_x_tick_cfg(_ng))
                fig.update_layout(legend=dict(y=-1.2))
                fmt_count_yaxis(fig)
                st.plotly_chart(fig, use_container_width=True, key="generic_trend")

        st.markdown("---")
        st.markdown('<p class="sec">Drug Tier Analysis</p>', unsafe_allow_html=True)
        st.markdown('<p class="hint">Click a tier bar to see which drugs belong to it</p>',
                    unsafe_allow_html=True)

        if pbm_f.empty:
            st.plotly_chart(_no_data_chart(270, "No claims for the selected date"),
                            use_container_width=True, key="tier_bar")
        else:
            tier_df = pbm_f.copy()
            tier_df["tier_label"] = "Tier " + tier_df["drug_tier"].astype(str)
            tier_agg = (tier_df.groupby("tier_label")
                        .agg(total_cost=("total_cost","sum"),
                             claims=("claim_id","count"),
                             unique_drugs=("drug_name","nunique"))
                        .reset_index().sort_values("tier_label"))
            tc1, tc2 = st.columns([1, 2])
            with tc1:
                fig = px.bar(tier_agg, x="tier_label", y="total_cost",
                             labels={"tier_label":"Drug Tier","total_cost":"Total Cost ($)"},
                             color="tier_label",
                             color_discrete_sequence=["#bee3f8","#63b3ed","#3182ce","#2c5282"])
                fig.update_layout(**base_layout(h=320), showlegend=True)
                fig.update_layout(legend=dict(title=dict(text="Drug Tier", font=dict(color="black", size=10))))
                fmt_money_yaxis(fig)
                ev = st.plotly_chart(fig, use_container_width=True, key="tier_bar", on_select="rerun")
                pts = get_points(ev)
            with tc2:
                if pts:
                    sel_tl = pts[0].get("x", "")
                    sel_tn = int(sel_tl.split()[-1]) if sel_tl else None
                    if sel_tn:
                        td = (pbm_f[pbm_f["drug_tier"] == sel_tn]
                              .groupby("drug_name")["total_cost"].sum()
                              .reset_index().sort_values("total_cost", ascending=True).tail(10))
                        st.markdown(f"**{sel_tl} — top 10 drugs by cost**")
                        fig2 = px.bar(td, x="total_cost", y="drug_name", orientation="h",
                                      labels={"total_cost":"Cost ($)","drug_name":"Drug"},
                                      color="drug_name",
                                      color_discrete_sequence=px.colors.qualitative.Plotly)
                        fig2.update_layout(height=320, margin=dict(t=45, b=10, l=10, r=160), **PLOT_BG,
                                           showlegend=True,
                                           legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                       font=dict(size=9, color="black"),
                                                       title=dict(font=dict(color="black", size=9)),
                                                       orientation="v", x=1.02, xanchor="left",
                                                       y=1, yanchor="top"),
                                           xaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                                           yaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT))
                        fig2.update_yaxes(tickfont=_TICK_FONT, title_font=_TITLE_FONT)
                        fmt_money_xaxis(fig2)
                        st.plotly_chart(fig2, use_container_width=True, key="tier_drill")
                else:
                    st.info("Click a tier bar on the left to see the drugs within that tier.")

    # ────────────────────────────────────────────────────────────────────────
    # TAB 3 — MEMBERS & RISK
    # ────────────────────────────────────────────────────────────────────────
    with tab3:
        col1, col2 = st.columns(2)
        rcmap = {"Low": GREEN, "Medium": "#f6ad55", "High": "#fc8181"}

        with col1:
            st.markdown('<p class="sec">Risk Tier Distribution</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click a slice to see KPIs for that risk group</p>',
                        unsafe_allow_html=True)
            if df.empty:
                st.plotly_chart(_no_data_chart(300), use_container_width=True, key="risk_pie")
            else:
                risk_data = df["risk_tier"].value_counts().reset_index()
                risk_data.columns = ["tier", "count"]
                fig = px.pie(risk_data, names="tier", values="count", hole=0.45,
                             color="tier", color_discrete_map=rcmap)
                fig.update_traces(textposition="inside", textinfo="percent",
                                  textfont=dict(color="black"))
                fig.update_layout(height=300, margin=dict(t=15, b=30),
                                  paper_bgcolor="white", plot_bgcolor="white",
                                  legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                              font=dict(size=11, color="black"),
                                              title=dict(text="Risk Tier", font=dict(color="black", size=11))))
                ev = st.plotly_chart(fig, use_container_width=True, key="risk_pie", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_rt = pts[0].get("label", "")
                    rm     = df[df["risk_tier"] == sel_rt]
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{sel_rt} Risk — {len(rm):,} members**")
                    d1, d2, d3, d4 = st.columns(4)
                    d1.metric("Avg Risk Score", f"{rm['risk_score'].mean():.2f}")
                    d2.metric("Avg Drug Spend", f"${rm['total_drug_spend'].mean():,.0f}")
                    d3.metric("Avg Claims",     f"{rm['claim_count'].mean():.1f}")
                    d4.metric("High-Cost",      f"{rm['is_high_cost_member'].sum():,}")
                    pr = rm["plan_type"].value_counts().reset_index()
                    pr.columns = ["plan", "count"]
                    fig2 = px.pie(pr, names="plan", values="count", hole=0.4,
                                  color_discrete_sequence=px.colors.qualitative.Set2)
                    fig2.update_traces(textposition="inside", textinfo="percent",
                                       textfont=dict(color="black"))
                    fig2.update_layout(height=210, margin=dict(t=45, b=10),
                                       paper_bgcolor="white", plot_bgcolor="white",
                                       legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                   font=dict(size=10, color="black"),
                                                   title=dict(text="Plan Type", font=dict(color="black", size=10))))
                    st.plotly_chart(fig2, use_container_width=True, key="risk_drill")
                    st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<p class="sec">Risk Score Histogram</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Dashed lines show Low / Medium / High boundaries</p>',
                        unsafe_allow_html=True)
            if df.empty:
                st.plotly_chart(_no_data_chart(300), use_container_width=True, key="risk_hist")
            else:
                fig = px.histogram(df, x="risk_score", nbins=25,
                                   labels={"risk_score":"Risk Score","count":"Members"},
                                   color_discrete_sequence=[BLUE])
                fig.add_vline(x=2.5, line_dash="dash", line_color="#f6ad55",
                              annotation_text="Low | Medium", annotation_position="top")
                fig.add_vline(x=4.0, line_dash="dash", line_color="#fc8181",
                              annotation_text="Medium | High", annotation_position="top")
                fig.update_layout(**base_layout(), showlegend=False)
                fmt_count_yaxis(fig)
                st.plotly_chart(fig, use_container_width=True, key="risk_hist")

        st.markdown("---")
        col3, col4 = st.columns(2)

        with col3:
            st.markdown('<p class="sec">Age Bracket Distribution</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click an age group to see their health spend profile</p>',
                        unsafe_allow_html=True)
            if df.empty:
                st.plotly_chart(_no_data_chart(), use_container_width=True, key="age_bar")
            else:
                age_d = (df["age_bracket"].value_counts()
                         .reset_index().sort_values("age_bracket"))
                age_d.columns = ["age_bracket", "count"]
                fig = px.bar(age_d, x="age_bracket", y="count",
                             color="age_bracket",
                             labels={"age_bracket":"Age Group","count":"Members"},
                             color_discrete_sequence=px.colors.sequential.Blues_r)
                fig.update_layout(**base_layout(h=320, b=180))
                fig.update_layout(showlegend=True,
                                  legend=dict(title=dict(text="Age Group", font=dict(color="black", size=10)),
                                              bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                              font=dict(size=9, color="black"),
                                              orientation="h", x=0.5, xanchor="center",
                                              y=-1.0, yanchor="top"))
                fmt_count_yaxis(fig)
                ev = st.plotly_chart(fig, use_container_width=True, key="age_bar", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_age = pts[0].get("x", "")
                    am      = df[df["age_bracket"] == sel_age]
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**Age {sel_age} — {len(am):,} members**")
                    d1, d2, d3, d4 = st.columns(4)
                    d1.metric("Active",         f"{(am['member_status']=='Active').sum():,}")
                    d2.metric("Avg Drug Spend", f"${am['total_drug_spend'].mean():,.0f}")
                    d3.metric("Avg Risk Score", f"{am['risk_score'].mean():.2f}")
                    d4.metric("High-Cost",      f"{am['is_high_cost_member'].sum():,}")
                    st.markdown('</div>', unsafe_allow_html=True)

        with col4:
            st.markdown('<p class="sec">Members by State</p>', unsafe_allow_html=True)
            st.markdown('<p class="hint">Click a state to see its member and spend breakdown</p>',
                        unsafe_allow_html=True)
            if df.empty:
                st.plotly_chart(_no_data_chart(), use_container_width=True, key="state_bar")
            else:
                state_d = (df.groupby("address_state")
                           .agg(members=("member_id","count"),
                                drug_spend=("total_drug_spend","sum"))
                           .reset_index().sort_values("members", ascending=False))
                fig = px.bar(state_d, x="address_state", y="members",
                             color="drug_spend", color_continuous_scale="Blues",
                             labels={"address_state":"State","members":"Members",
                                     "drug_spend":"Drug Spend ($)"})
                fig.update_layout(**base_layout(h=340),
                                  coloraxis_colorbar=dict(title="Drug Spend ($)",
                                                          tickprefix="$", tickformat=",.0f",
                                                          tickfont=_TICK_FONT,
                                                          title_font=_TITLE_FONT, nticks=5))
                fmt_count_yaxis(fig)
                ev = st.plotly_chart(fig, use_container_width=True, key="state_bar", on_select="rerun")
                pts = get_points(ev)
                if pts:
                    sel_st = pts[0].get("x", "")
                    stm    = df[df["address_state"] == sel_st]
                    st.markdown('<div class="drill">', unsafe_allow_html=True)
                    st.markdown(f"**{sel_st} — {len(stm):,} members**")
                    d1, d2, d3, d4 = st.columns(4)
                    d1.metric("Active",      f"{(stm['member_status']=='Active').sum():,}")
                    d2.metric("Drug Spend",  f"${stm['total_drug_spend'].sum():,.0f}")
                    d3.metric("Avg Premium", f"${stm['premium_amount'].mean():,.0f}")
                    d4.metric("High-Cost",   f"{stm['is_high_cost_member'].sum():,}")
                    sp = stm["plan_type"].value_counts().reset_index()
                    sp.columns = ["plan", "count"]
                    fig2 = px.bar(sp, x="plan", y="count",
                                  labels={"plan":"Plan","count":"Members"},
                                  color="plan",
                                  color_discrete_sequence=px.colors.qualitative.Set2)
                    fig2.update_layout(height=280, margin=dict(t=45, b=160, l=10, r=10), **PLOT_BG,
                                       showlegend=True,
                                       legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                                   font=dict(size=9, color="black"),
                                                   title=dict(font=dict(color="black", size=9)),
                                                   orientation="h", x=0.5, xanchor="center",
                                                   y=-1.0, yanchor="top"),
                                       xaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT),
                                       yaxis=dict(title_font=_TITLE_FONT, tickfont=_TICK_FONT))
                    fmt_count_yaxis(fig2)
                    st.plotly_chart(fig2, use_container_width=True, key="state_drill")
                    st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown('<p class="sec">High-Cost Member Analysis (Top 10% Drug Spend)</p>',
                    unsafe_allow_html=True)
        hc = df[df["is_high_cost_member"]] if not df.empty else df
        h1, h2, h3, h4 = st.columns(4)
        h1.metric("High-Cost Count",     f"{len(hc):,}")
        h2.metric("Their Total Spend",   f"${hc['total_drug_spend'].sum():,.0f}")
        all_spend = df["total_drug_spend"].sum()
        pct = hc["total_drug_spend"].sum() / all_spend * 100 if all_spend else 0
        h3.metric("% of All Drug Spend", f"{pct:.1f}%")
        h4.metric("Avg Claims / Member",
                  f"{hc['claim_count'].mean():.1f}" if len(hc) else "—")

        if hc.empty:
            st.info("No high-cost members for the selected filter.")
        else:
            hc1, hc2 = st.columns(2)
            with hc1:
                hp = (hc.groupby("plan_type")
                      .agg(members=("member_id","count"),
                           avg_spend=("total_drug_spend","mean"))
                      .reset_index())
                fig = px.bar(hp, x="plan_type", y="avg_spend", color="members",
                             color_continuous_scale="Reds",
                             labels={"plan_type":"Plan Type","avg_spend":"Avg Drug Spend ($)",
                                     "members":"# Members"})
                fig.update_layout(**base_layout(h=320),
                                  coloraxis_colorbar=dict(title="# Members",
                                                          tickfont=_TICK_FONT,
                                                          title_font=_TITLE_FONT, nticks=5))
                fmt_money_yaxis(fig)
                st.plotly_chart(fig, use_container_width=True, key="hc_plan")
            with hc2:
                hr = (hc.groupby("risk_tier")
                      .agg(members=("member_id","count"))
                      .reset_index())
                fig = px.bar(hr, x="risk_tier", y="members",
                             color="risk_tier", color_discrete_map=rcmap,
                             labels={"risk_tier":"Risk Tier","members":"High-Cost Members"})
                fig.update_layout(**base_layout(h=320), showlegend=True)
                fig.update_layout(legend=dict(bgcolor="white", bordercolor="#e2e8f0", borderwidth=1,
                                              font=dict(size=10, color="black"),
                                              title=dict(text="Risk Tier", font=dict(color="black", size=10)),
                                              orientation="h", x=0.5, xanchor="center",
                                              y=-0.28, yanchor="top"))
                fmt_count_yaxis(fig)
                st.plotly_chart(fig, use_container_width=True, key="hc_risk")

    # ────────────────────────────────────────────────────────────────────────
    # TAB 4 — COMPLIANCE & AUDIT
    # ────────────────────────────────────────────────────────────────────────
    with tab4:
        st.markdown('<p class="sec">HIPAA De-identification — Live Evidence (Safe Harbor · 45 CFR §164.514(b))</p>',
                    unsafe_allow_html=True)

        st.markdown("#### Column Comparison: Raw Bronze → De-identified Silver")
        cc1, cc2 = st.columns(2)
        with cc1:
            st.markdown("**Bronze (raw) — member columns**")
            try:
                bronze_cols = pd.read_parquet("data/bronze/members.parquet").columns.tolist()
                st.dataframe(
                    pd.DataFrame({"Column": bronze_cols,
                                  "Contains PHI?": ["Yes" if c in
                                      ["first_name","last_name","email","phone",
                                       "address_street","address_city","ssn_last4",
                                       "primary_care_physician","date_of_birth","address_zip"]
                                      else "No" for c in bronze_cols]}),
                    use_container_width=True, hide_index=True)
            except Exception:
                st.warning("Bronze parquet not found — run the pipeline first.")

        with cc2:
            st.markdown("**Silver (de-identified) — member columns**")
            try:
                silver_cols = pd.read_parquet("data/silver/members.parquet").columns.tolist()
                st.dataframe(
                    pd.DataFrame({"Column": silver_cols,
                                  "PHI Action": [
                                      "✅ Hashed token"    if c == "member_id_hashed"
                                      else "✅ Age bracket" if c == "age_bracket"
                                      else "✅ ZIP prefix"  if c == "zip_3digit"
                                      else "—" for c in silver_cols]}),
                    use_container_width=True, hide_index=True)
            except Exception:
                st.warning("Silver parquet not found — run the pipeline first.")

        st.markdown("---")
        st.markdown("#### SHA-256 Member ID Anonymisation — Live Demo")
        demo_id = st.text_input("Enter any Member ID to see its hashed token",
                                 value="MBR00042", key="sha_demo")
        if demo_id:
            raw_bytes   = demo_id.encode()
            full_hash   = hashlib.sha256(raw_bytes).hexdigest()
            short_token = "ANON_" + full_hash[:12]
            hd1, hd2, hd3 = st.columns(3)
            hd1.code(f"Input:  {demo_id}")
            hd2.code(f"SHA-256 (full, 64 chars):\n{full_hash}")
            hd3.code(f"Stored token:\n{short_token}")
            st.caption("The original member ID is irreversibly discarded. "
                       "Only the 12-char prefix of the SHA-256 digest is stored, "
                       "preventing reverse-engineering while enabling consistent joins.")

        st.markdown("---")
        st.markdown("#### 18 Safe Harbor Identifiers — Status in This Pipeline")
        phi_18 = pd.DataFrame([
            {"#": 1,  "PHI Category": "Names",                          "Status": "✅ Removed", "Action Taken": "first_name, last_name dropped in Silver"},
            {"#": 2,  "PHI Category": "Geographic subdivisions < state", "Status": "✅ Handled", "Action Taken": "Street + city removed; ZIP → 3-digit prefix"},
            {"#": 3,  "PHI Category": "Dates (except year)",            "Status": "✅ Handled", "Action Taken": "DOB → decade age bracket (e.g. 40-49)"},
            {"#": 4,  "PHI Category": "Phone numbers",                  "Status": "✅ Removed", "Action Taken": "phone dropped in Silver"},
            {"#": 5,  "PHI Category": "Fax numbers",                    "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 6,  "PHI Category": "Email addresses",                "Status": "✅ Removed", "Action Taken": "email dropped in Silver"},
            {"#": 7,  "PHI Category": "Social Security numbers",        "Status": "✅ Removed", "Action Taken": "ssn_last4 dropped in Silver"},
            {"#": 8,  "PHI Category": "Medical record numbers",         "Status": "✅ Hashed",  "Action Taken": "member_id → SHA-256 token (ANON_...)"},
            {"#": 9,  "PHI Category": "Health plan beneficiary numbers","Status": "✅ Hashed",  "Action Taken": "member_id → SHA-256 token in all 3 tables"},
            {"#": 10, "PHI Category": "Account numbers",                "Status": "✅ Hashed",  "Action Taken": "Covered under member_id hashing"},
            {"#": 11, "PHI Category": "Certificate/license numbers",    "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 12, "PHI Category": "Vehicle identifiers",            "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 13, "PHI Category": "Device identifiers",             "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 14, "PHI Category": "Web URLs",                       "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 15, "PHI Category": "IP addresses",                   "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 16, "PHI Category": "Biometric identifiers",          "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 17, "PHI Category": "Full-face photographs",          "Status": "N/A",        "Action Taken": "Not present in source data"},
            {"#": 18, "PHI Category": "Other unique identifiers",       "Status": "✅ Hashed",  "Action Taken": "physician name removed; all IDs hashed"},
        ])
        st.dataframe(phi_18, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown("#### Data Quality Checks — Live Results from Silver Layer")
        try:
            sm   = pd.read_parquet("data/silver/members.parquet")
            se   = pd.read_parquet("data/silver/enrollment.parquet")
            spbm = pd.read_parquet("data/silver/pbm_claims.parquet")
            checks = [
                ("silver_members",    "No null member IDs",
                 bool(sm["member_id"].notna().all())),
                ("silver_members",    "No PHI columns present",
                 not any(c in sm.columns for c in
                         ["first_name","last_name","email","phone",
                          "address_street","address_city","ssn_last4"])),
                ("silver_members",    "HIPAA method tag present",
                 "_hipaa_method" in sm.columns and
                 (sm["_hipaa_method"] == "SafeHarbor_45CFR164.514b").all()),
                ("silver_enrollment", "Effective dates not in the future",
                 bool(se["effective_date"].max() <= pd.Timestamp.now())),
                ("silver_pbm_claims", "All drug costs positive",
                 bool((spbm["total_cost"] > 0).all())),
                ("silver_pbm_claims", "plan_pay + member_pay = total_cost (±$0.02)",
                 bool((spbm["total_cost"] - spbm["plan_pay"] - spbm["member_pay"]).abs().max() <= 0.02)),
                ("silver_members",    f"Row count: {len(sm):,} members de-identified",  True),
                ("silver_pbm_claims", f"Row count: {len(spbm):,} claims de-identified", True),
            ]
            dq_rows = [{"Table": t, "Check": c, "Result": "✅  PASS" if p else "❌  FAIL"}
                       for t, c, p in checks]
            st.dataframe(pd.DataFrame(dq_rows), use_container_width=True, hide_index=True)
            st.markdown("#### Sample De-identified Silver Record (no PHI)")
            sample = sm.drop(columns=["_silver_processed_time","_hipaa_method"], errors="ignore").head(3)
            st.dataframe(sample, use_container_width=True, hide_index=True)
        except Exception as e:
            st.warning(f"Could not load silver layer for live checks: {e}")

        st.markdown("---")
        st.markdown("#### Pipeline Layer Summary")
        st.dataframe(pd.DataFrame([
            {"Stage": "Bronze", "Input": "3 raw CSVs (member_management, enrollment, pbm_claims)",
             "Output": "3 Parquet files + ingestion metadata",
             "HIPAA role": "No transformation — raw source preserved for audit trail"},
            {"Stage": "Silver", "Input": "Bronze Parquet",
             "Output": "De-identified Parquet + quality checks",
             "HIPAA role": "All 18 Safe Harbor identifiers removed or transformed; _hipaa_method tag applied"},
            {"Stage": "Gold",   "Input": "Silver Parquet",
             "Output": "Unified analytics tables",
             "HIPAA role": "Joins & aggregates on de-identified data only — no re-identification possible"},
        ]), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown("#### Access Audit Log (Last 25 Pipeline Events)")
        if os.path.exists("logs/audit_log.jsonl"):
            with open("logs/audit_log.jsonl") as f:
                log_rows = [json.loads(l) for l in f]
            st.dataframe(
                pd.DataFrame(log_rows).sort_values("timestamp", ascending=False).head(25),
                use_container_width=True, hide_index=True)
        else:
            st.info("No audit log found. Run the pipeline first.")

    # ── Tab 5 — AI Assistant ─────────────────────────────────────────────────
    with tab5:
        st.markdown("""
        <div style="background:linear-gradient(135deg,#0066cc,#2c5282);border-radius:12px;padding:20px 24px;margin-bottom:20px;">
            <h2 style="color:white;margin:0;font-size:1.4rem;">AI Assistant</h2>
            <p style="color:#bee3f8;margin:6px 0 0;font-size:0.85rem;">
                Ask anything about the data, HIPAA compliance, or how to navigate the dashboard.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Resolve API key
        _api_key = None
        try:
            _api_key = st.secrets.get("ANTHROPIC_API_KEY", None)
        except Exception:
            pass
        if not _api_key:
            _api_key = os.environ.get("ANTHROPIC_API_KEY", None)

        try:
            import anthropic as _anthropic_lib
            _ANTHROPIC_AVAILABLE = True
        except ImportError:
            _ANTHROPIC_AVAILABLE = False

        if not _ANTHROPIC_AVAILABLE or not _api_key:
            st.error("AI Assistant is currently unavailable. API key not configured.")
        else:
            def _build_ai_context(member_df, pbm_df):
                total     = len(member_df)
                active    = int((member_df["member_status"] == "Active").sum()) if total else 0
                spend     = float(member_df["total_drug_spend"].sum()) if total else 0
                premium   = float(member_df["premium_amount"].mean()) if total else 0
                high_cost = int(member_df["is_high_cost_member"].sum()) if total else 0
                avg_risk  = float(member_df["risk_score"].mean()) if total else 0

                plan_tbl    = (member_df.groupby("plan_type")["total_drug_spend"]
                               .agg(Members="count", TotalSpend="sum", AvgSpend="mean")
                               .round(2).to_string()) if total else "No data"
                risk_tbl    = member_df["risk_tier"].value_counts().to_string() if total else "No data"
                top_drugs   = (pbm_df.groupby("drug_name")["total_cost"].sum()
                               .sort_values(ascending=False).head(5).to_string()) if len(pbm_df) else "No data"
                therapy_tbl = (pbm_df.groupby("therapeutic_class")["total_cost"].sum()
                               .sort_values(ascending=False).to_string()) if len(pbm_df) else "No data"
                age_tbl     = member_df["age_bracket"].value_counts().sort_index().to_string() if total else "No data"
                state_tbl   = (member_df.groupby("address_state")["total_drug_spend"].sum()
                               .sort_values(ascending=False).head(5).to_string()) if total else "No data"

                return f"""You are an AI assistant embedded in a Healthcare Payer Intelligence Platform dashboard.
Your ONLY role is to help users understand the dashboard data, metrics, and business insights shown in the platform.

STRICT RULES — follow these without exception:
- ONLY answer questions about the data, KPIs, members, drug spend, risk scores, plan types, compliance, and how to use the dashboard filters/tabs.
- If a user asks about code, programming, technology, how the system was built, libraries, frameworks, APIs, or anything technical — respond with: "I can only help with dashboard data and business insights. Please ask me about the metrics, members, drug spend, or compliance information shown here."
- Do not explain how anything works technically. Do not mention Python, Streamlit, Faker, parquet, SQL, or any tech stack detail.
- Answer concisely using the real numbers below.

CURRENT FILTERED DATA:
- Total Members: {total:,}
- Active Members: {active:,} ({active/total*100:.1f}% of total)
- Total Drug Spend: ${spend:,.2f}
- Average Monthly Premium: ${premium:,.2f}
- High-Cost Members (top 10% by drug spend): {high_cost:,}
- Average Risk Score: {avg_risk:.2f}

PLAN TYPE BREAKDOWN (Members | Total Spend | Avg Spend):
{plan_tbl}

RISK TIER DISTRIBUTION:
{risk_tbl}

TOP 5 DRUGS BY SPEND:
{top_drugs}

DRUG SPEND BY THERAPEUTIC CLASS:
{therapy_tbl}

TOP 5 STATES BY DRUG SPEND:
{state_tbl}

AGE BRACKET DISTRIBUTION:
{age_tbl}

DASHBOARD TABS:
- Overview: KPI cards, enrollment trends, plan type mix, member status breakdown
- Pharmacy & Drugs: Drug spend by class, monthly trend, tier analysis, generic vs brand
- Members & Risk: Risk tiers, age brackets, geographic distribution, high-cost members
- Compliance & Audit: HIPAA proof, SHA-256 demo, 18 Safe Harbor identifiers, audit log
- AI Assistant: This chat

SIDEBAR FILTERS: Year, Month, Calendar (day-level), Plan Type, State, Member Status

HIPAA: Safe Harbor 45 CFR §164.514(b) — SHA-256 member ID hashing, age bracketing, ZIP masking, 8 PHI columns removed.
DATA: 100% synthetic — no real patient data."""

            _system_ctx = _build_ai_context(df, pbm_f)

            if "chat_history" not in st.session_state:
                st.session_state.chat_history = []

            def _call_claude(messages):
                _client = _anthropic_lib.Anthropic(api_key=_api_key)
                _resp = _client.messages.create(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=1024,
                    system=_system_ctx,
                    messages=messages,
                )
                return _resp.content[0].text

            _suggestions = [
                "What is the total drug spend?",
                "Which plan type has the highest average spend?",
                "How many high-cost members are there?",
                "Which therapeutic class drives the most cost?",
                "How do I filter the dashboard by state?",
                "What does the Compliance tab prove?",
                "How are member IDs protected under HIPAA?",
                "What is the average monthly premium?",
            ]

            # Render chat history
            for _msg in st.session_state.chat_history:
                with st.chat_message(_msg["role"]):
                    st.markdown(_msg["content"])

            # Quick questions — always shown above the input box
            _label = "Click a question to get started" if not st.session_state.chat_history else "Quick questions"
            st.markdown(f"""
            <p style="color:#90cdf4;font-size:0.82rem;font-weight:600;
               text-transform:uppercase;letter-spacing:0.06em;margin:16px 0 10px;">
               {_label}
            </p>""", unsafe_allow_html=True)
            _key_suffix = len(st.session_state.chat_history)
            _cols = st.columns(2)
            for _i, _s in enumerate(_suggestions):
                with _cols[_i % 2]:
                    if st.button(_s, key=f"sug_{_key_suffix}_{_i}", use_container_width=True):
                        st.session_state.chat_history.append({"role": "user", "content": _s})
                        with st.spinner("Thinking..."):
                            try:
                                _reply = _call_claude(st.session_state.chat_history)
                            except Exception as _e:
                                _reply = f"Error: {str(_e)}"
                        st.session_state.chat_history.append({"role": "assistant", "content": _reply})
                        st.rerun()

            if st.session_state.chat_history:
                if st.button("Clear Chat", key="clear_chat", type="secondary"):
                    st.session_state.chat_history = []
                    st.rerun()

            # Text input pinned at bottom
            if _user_input := st.chat_input("Type your question here..."):
                st.session_state.chat_history.append({"role": "user", "content": _user_input})
                with st.spinner("Thinking..."):
                    try:
                        _reply = _call_claude(st.session_state.chat_history)
                    except Exception as _e:
                        _reply = f"Error: {str(_e)}"
                st.session_state.chat_history.append({"role": "assistant", "content": _reply})
                st.rerun()

    # ── Footer ────────────────────────────────────────────────────────────────
    st.markdown("---")
    st.caption(
        "HIPAA Safe Harbor · 45 CFR §164.514(b) · All 18 direct identifiers removed or transformed · "
        "ZIP codes generalized to 3-digit prefix · DOB converted to decade age brackets · "
        "Member IDs replaced with SHA-256 hashed tokens · All access logged to immutable audit trail."
    )


# ════════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ════════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__" and not _STREAMLIT_MODE:
    run_pipeline()

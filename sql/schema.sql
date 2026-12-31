-- Healthcare Insurance Analytics — star schema (SQLite / ANSI SQL compatible)
-- Sample/demo structure only. No real personal or health data.
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS dim_date (
  date_key INTEGER PRIMARY KEY, full_date DATE NOT NULL UNIQUE,
  year INTEGER NOT NULL, quarter INTEGER NOT NULL, month INTEGER NOT NULL,
  month_name TEXT NOT NULL, year_month TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS dim_member (
  member_id TEXT PRIMARY KEY, gender TEXT, age INTEGER, age_group TEXT,
  region TEXT, city TEXT, plan_type TEXT,
  diabetes_flag INTEGER DEFAULT 0, hypertension_flag INTEGER DEFAULT 0,
  asthma_flag INTEGER DEFAULT 0, heart_disease_flag INTEGER DEFAULT 0,
  enrollment_date DATE, member_status TEXT);
CREATE TABLE IF NOT EXISTS dim_policy (
  policy_id TEXT PRIMARY KEY, member_id TEXT REFERENCES dim_member(member_id),
  plan_type TEXT, policy_start_date DATE, policy_end_date DATE,
  policy_status TEXT, renewed_flag INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS dim_provider (
  provider_id TEXT PRIMARY KEY, provider_name TEXT NOT NULL, provider_type TEXT,
  region TEXT, city TEXT, network_status TEXT);
CREATE TABLE IF NOT EXISTS dim_diagnosis (
  diagnosis_code TEXT PRIMARY KEY, diagnosis_name TEXT, category TEXT,
  chronic_flag INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS fact_claims (
  claim_id TEXT PRIMARY KEY,
  date_key INTEGER REFERENCES dim_date(date_key),
  member_id TEXT REFERENCES dim_member(member_id),
  policy_id TEXT REFERENCES dim_policy(policy_id),
  provider_id TEXT REFERENCES dim_provider(provider_id),
  diagnosis_code TEXT REFERENCES dim_diagnosis(diagnosis_code),
  claim_type TEXT, status TEXT,
  claimed_amount REAL DEFAULT 0, approved_amount REAL DEFAULT 0, paid_amount REAL DEFAULT 0,
  submission_date DATE, settlement_date DATE, settlement_days INTEGER,
  denial_reason TEXT, length_of_stay_days INTEGER DEFAULT 0,
  emergency_flag INTEGER DEFAULT 0, fraud_flag INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS fact_premiums (
  premium_id TEXT PRIMARY KEY,
  date_key INTEGER REFERENCES dim_date(date_key),
  member_id TEXT REFERENCES dim_member(member_id),
  policy_id TEXT REFERENCES dim_policy(policy_id),
  premium_amount REAL DEFAULT 0, collected_amount REAL DEFAULT 0, payment_status TEXT);
CREATE INDEX IF NOT EXISTS idx_claims_date ON fact_claims(date_key);
CREATE INDEX IF NOT EXISTS idx_claims_provider ON fact_claims(provider_id);
CREATE INDEX IF NOT EXISTS idx_claims_member ON fact_claims(member_id);
CREATE INDEX IF NOT EXISTS idx_premiums_date ON fact_premiums(date_key);

# Data Model — Healthcare Insurance Analytics

Star schema designed for claims/premium analytics. Sample/demo data only — no real personal or health data.

## Fact tables
| Table | Grain | Key measures |
|---|---|---|
| `fact_claims` | one row per claim | claimed / approved / paid amount, settlement days, length of stay, emergency & fraud flags |
| `fact_premiums` | one row per policy per premium month | premium amount, collected amount |

## Dimension tables
| Table | Attributes |
|---|---|
| `dim_member` | gender, age, age group, region, city, plan type, chronic-condition flags |
| `dim_policy` | plan type, start/end dates, status, renewed flag |
| `dim_provider` | provider name/type, region, city, network status |
| `dim_diagnosis` | ICD-10 code, diagnosis name, category, chronic flag |
| `dim_date` | date, year, quarter, month, month name, year-month |

## Relationships
- `fact_claims.date_key / member_id / policy_id / provider_id / diagnosis_code` → matching dimensions (many-to-one).
- `fact_premiums.date_key / member_id / policy_id` → matching dimensions (many-to-one).
- Filter direction: dimension → fact (single direction), so slicers on region/plan/date scope both facts consistently — this is what makes MLR (paid ÷ premium) respond correctly to member-segment filters.

## ETL rules
1. Ingest CSV/Excel/JSON; normalize English **and Arabic** headers to canonical names.
2. Clean: trim, de-duplicate by business key (claim/member/provider ID), parse Arabic-Indic digits, currency commas, multiple date formats.
3. Standardize claim status (Approved/Denied/Pending incl. Arabic equivalents), derive settlement days.
4. Data-quality checks: duplicates, negative amounts, invalid/missing dates, orphan member/provider IDs — reported, never silently dropped without a count.
5. Load dimensions first, then facts, into SQLite (DDL in `sql/schema.sql`); KPI queries in `sql/kpi_queries.sql`.

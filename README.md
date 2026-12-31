# Healthcare Insurance Analytics Dashboard

**Data Engineering & Data Analysis portfolio project** — an end-to-end healthcare insurance analytics solution: ETL pipeline, star-schema data warehouse, SQL + DAX KPI framework, an interactive web dashboard, and a Power BI version.

> ⚠️ All data in this repository is **sample/demo data** generated for demonstration. No real personal or health data is included.

## Screenshots

| Executive Overview | Claims Analysis |
|---|---|
| ![Executive Overview](docs/screenshots/01-executive-overview.png) | ![Claims Analysis](docs/screenshots/02-claims-analysis.png) |

| Providers / Hospitals | Financial Performance |
|---|---|
| ![Providers](docs/screenshots/03-providers.png) | ![Financial Performance](docs/screenshots/04-financial-performance.png) |

| Risk, Fraud & High-Cost | Upload Your Data |
|---|---|
| ![Risk and Fraud](docs/screenshots/05-risk-fraud-high-cost.png) | ![Upload Data](docs/screenshots/06-upload-data.png) |

## What it does

Insurance management often cannot see, in one place, whether premiums cover claims, which providers drive cost, why claims are denied, or how long settlement takes. This project answers those questions with a governed KPI layer on top of a clean dimensional model — and lets you **upload your own claims/members/policies/premiums/providers file (CSV, Excel, or JSON) and watch every KPI recalculate instantly**, with automatic English **and Arabic** column mapping, entirely in the browser (nothing is sent to a server).

### Dashboard pages
1. **Executive Overview** — premium vs. claims paid vs. MLR trend, headline KPIs, alerts, insights
2. **Claims Analysis** — approval/denial/pending, claim types, diagnoses, denial reasons, settlement SLA
3. **Members & Policies** — growth, retention/churn, plan/region/age mix, utilization
4. **Providers / Hospitals** — cost & volume ranking, denial and settlement per provider
5. **Financial Performance** — premium, collected premium, gross profit, PMPM, collection rate
6. **Risk, Fraud & High-Cost** — high-cost members, repeat claims, chronic prevalence, flagged claims

Design: **Glassmorphism** (frosted translucent “floating islands”, light borders, violet/teal aurora background) with light/dark glass toggle, global filters, heatmaps, funnel, sortable tables, CSV export, and threshold alerts (MLR > 85%, denial > 10%, settlement > 7 days).

## KPI framework

| KPI | Formula |
|---|---|
| Medical Loss Ratio (MLR) | `Total Claims Paid / Total Premium × 100` |
| PMPM | `Total Claims Paid / Member-Months` |
| Approval / Denial Rate | `Approved (or Denied) Claims / Total Claims × 100` |
| Avg Settlement Time | `AVG(settlement_date − submission_date)` in days |
| Settled Within SLA % | claims settled in ≤ 7 days / settled claims |
| Premium Collection Rate | `Collected Premium / Premium × 100` |
| Retention / Churn | renewed policies / eligible policies; churn = 1 − retention |
| Utilization Rate | members who claimed / total members |
| Claims per 1,000 Members | `Total Claims × 1000 / Total Members` |
| Average Claim / Paid per Claim | claimed (or paid) amount averaged over claims |
| Gross Profit | `Total Premium − Total Claims Paid` |
| Provider ranking | paid amount, denial rate, settlement days by provider |

SQL versions: [`sql/kpi_queries.sql`](sql/kpi_queries.sql) · DAX versions: [`powerbi/measures.dax`](powerbi/measures.dax)

## Architecture

```mermaid
flowchart LR
    A[Claims / Members / Policies<br/>Premiums / Providers<br/>CSV · Excel · JSON] --> B[ETL — Python<br/>normalize EN/AR headers<br/>clean · dedupe · validate]
    B --> C[(Star-schema warehouse<br/>fact_claims · fact_premiums<br/>dim_member · dim_policy<br/>dim_provider · dim_diagnosis · dim_date)]
    C --> D[SQL KPI queries]
    C --> E[Power BI semantic model<br/>TMDL + DAX measures]
    A --> F[Web dashboard<br/>in-browser upload & mapping]
    D --> G[Insights & alerts]
    E --> H[Power BI report — 6 pages]
    F --> I[Interactive dashboard — 6 tabs]
```

Data model details: [`docs/data-model.md`](docs/data-model.md) · DDL: [`sql/schema.sql`](sql/schema.sql)

## Tech stack

- **Data engineering:** Python (ETL, data-quality checks), SQL, dimensional modelling (star schema), SQLite
- **Data analysis / BI:** Power BI (PBIP/PBIR/TMDL semantic model, DAX, Power Query M, custom theme), KPI design
- **Web dashboard:** HTML/CSS/JavaScript (glassmorphism UI, in-browser CSV/Excel/JSON parsing, EN/AR header mapping)
- **Tools:** Git/GitHub, Excel/CSV templates

## Run it

### Web dashboard (no install)
Open [`index.html`](index.html) in any browser — or enable GitHub Pages (Settings → Pages → deploy from `main`, root) and open the published URL. Click **Upload data**, drop your file(s), review the auto-mapping, Apply. Templates: [`data/templates/`](data/templates/).

### ETL pipeline
```bash
python etl/pipeline.py --input-dir powerbi/sample-data --db out/healthcare.db --kpi-out out/kpis.json
```
Ingests CSV (Excel with `pip install openpyxl`), normalizes English/Arabic headers, de-duplicates, reports data-quality issues, loads the SQLite star schema, and prints/exports KPIs (sample run: MLR 74.6%, denial rate 9.0%, avg settlement 7.5 days on the bundled sample data).

### Power BI
Open `powerbi/HealthcareInsuranceAnalytics.pbip` in Power BI Desktop (enable the PBIP preview feature if needed), point the `pDataFolder` parameter at `powerbi/sample-data`, Refresh, then Save As `.pbix`. Full steps — including the CSV + DAX + theme kit fallback — in [`powerbi/README.md`](powerbi/README.md).

## Project structure

```
├── index.html                  # Interactive web dashboard (standalone)
├── docs/
│   ├── data-model.md           # Star schema, relationships, ETL rules
│   └── screenshots/            # Dashboard screenshots (sample data)
├── etl/pipeline.py             # Python ETL → SQLite star schema + KPI export
├── sql/
│   ├── schema.sql              # Warehouse DDL
│   └── kpi_queries.sql         # KPI queries (MLR, PMPM, denial, provider ranking…)
├── data/templates/             # Upload templates (claims/members/policies/providers)
└── powerbi/
    ├── HealthcareInsuranceAnalytics.pbip        # Power BI Project entry point
    ├── HealthcareInsuranceAnalytics.Report/     # PBIR report (6 pages)
    ├── HealthcareInsuranceAnalytics.SemanticModel/  # TMDL model + DAX measures
    ├── sample-data/            # Import-ready sample CSVs
    ├── measures.dax            # All KPI DAX measures
    ├── power-query.m           # Power Query cleaning/typing pattern
    ├── theme.json              # Purple Glassmorphism-inspired theme
    └── README.md               # Power BI step-by-step guide
```

## Author

**Mostafa Mohamed Mostafa Hamed** — Data Analyst (4+ years) · Power BI / DAX · SQL · Python · Alteryx · Excel
GitHub: [@MustafaHamed11](https://github.com/MustafaHamed11)

## Contributors

Built by **Mostafa Mohamed Mostafa Hamed** ([@MustafaHamed11](https://github.com/MustafaHamed11)) with **WOLF**, his Muse AI pair-programming assistant. See [CONTRIBUTORS.md](CONTRIBUTORS.md).


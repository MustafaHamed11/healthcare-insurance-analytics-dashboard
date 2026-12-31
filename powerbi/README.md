# Power BI Version — Healthcare Insurance Analytics

Two ways to use this in Power BI Desktop. **No fake `.pbix` is included** — a real `.pbix` can only be produced by Power BI Desktop itself; you create it in step 5 below with Save As.

> Validation level (honest): the PBIP below was authored as text (PBIR JSON + TMDL) following Microsoft's documented Power BI Project format, and every JSON file was machine-validated for syntax and cross-references in this repo. It was **not** opened in Power BI Desktop during authoring (authored on Linux, where Desktop does not run), so treat the first open as a verification step. The CSV + DAX + theme kit (Option B) works regardless.

## Option A — Open the Power BI Project (PBIP)

1. Install/update **Power BI Desktop**. If the PBIP option is missing: *File → Options and settings → Options → Preview features → enable “Power BI Project (.pbip) save option”*, then restart Desktop.
2. Copy this whole repository to a short local path, e.g. `C:\HealthcareInsuranceAnalytics\`.
3. Open `powerbi/HealthcareInsuranceAnalytics.pbip`.
4. When prompted about the data source, set the **`pDataFolder`** parameter to your sample-data folder, e.g. `C:\HealthcareInsuranceAnalytics\powerbi\sample-data` (*Transform data → Manage parameters*), then **Refresh**. The semantic model loads the sample CSVs through Power Query partitions.
5. Check the 6 report pages (Executive Overview, Claims Analysis, Members & Policies, Providers, Financial Performance, Risk Fraud & High-Cost), then *File → Save As → Power BI file (.pbix)* to produce your `.pbix`.

## Option B — Build it from the kit (always works)

1. *Get data → Text/CSV* and import all four files in `sample-data/` (`claims.csv`, `members.csv`, `policies_premiums.csv`, `providers.csv`). Sample/demo data only.
2. In *Transform data*, apply the typing/cleaning pattern in `power-query.m` (promote headers, set types, trim, de-duplicate by ID, add `settlement_days`).
3. Create the star-schema relationships in Model view (many-to-one, single direction dimension → fact):
   - `fact_claims[member_id] → dim_member[member_id]`, `[provider_id] → dim_provider`, `[policy_id] → dim_policy`, `[date_key] → dim_date`, `[diagnosis_code] → dim_diagnosis`
   - `fact_premiums[member_id] → dim_member`, `[policy_id] → dim_policy`, `[date_key] → dim_date`
   (Rename imported tables to `fact_claims`, `fact_premiums`, `dim_member`, `dim_provider`; derive `dim_policy`/`dim_date`/`dim_diagnosis` as in the PBIP partitions / `docs/data-model.md`.)
4. Paste the measures from `measures.dax` (*Modeling → New measure*, one at a time): Total Premium, Total Claims Paid, Medical Loss Ratio %, PMPM, Approval/Denial Rate %, Avg Settlement Days, Retention, Utilization, provider ranking, and more (29 measures).
5. *View → Themes → Browse for themes* → apply `theme.json` (Purple Glassmorphism-inspired).
6. Build the 6 pages with KPI cards, a premium-vs-paid trend, claim-type/provider bars, plan donut, and slicers (region, plan, status, claim type) — mirroring the web dashboard screenshots in `../docs/screenshots/`.
7. *File → Save As → .pbix*.

## Replace sample data with your own

Keep the same column names (see `../data/templates/`), overwrite the CSVs in `sample-data/` (or repoint `pDataFolder` / each query's source), and Refresh. Every measure and visual recalculates. Never commit real member/health data to a public repo.

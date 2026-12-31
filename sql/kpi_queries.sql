-- Healthcare Insurance KPI queries (SQLite / ANSI SQL)
-- 1) Medical Loss Ratio (MLR)
SELECT ROUND(100.0*(SELECT SUM(paid_amount) FROM fact_claims)
  / NULLIF((SELECT SUM(premium_amount) FROM fact_premiums),0),2) AS medical_loss_ratio_pct;
-- 2) Approval / denial / pending rates
SELECT status, COUNT(*) AS claims,
  ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),2) AS pct_of_claims
FROM fact_claims GROUP BY status;
-- 3) PMPM (paid cost per member per month)
SELECT ROUND(SUM(paid_amount)/NULLIF((SELECT COUNT(DISTINCT member_id||'-'||date_key) FROM fact_premiums),0),2) AS pmpm
FROM fact_claims;
-- 4) Average settlement time + SLA (<= 7 days)
SELECT ROUND(AVG(settlement_days),2) AS avg_settlement_days,
  ROUND(100.0*SUM(CASE WHEN settlement_days<=7 THEN 1 ELSE 0 END)/NULLIF(COUNT(settlement_days),0),2) AS settled_within_sla_pct
FROM fact_claims WHERE settlement_days IS NOT NULL;
-- 5) Monthly premium vs paid vs MLR trend
SELECT d.year_month, SUM(p.premium_amount) AS premium,
  (SELECT SUM(c.paid_amount) FROM fact_claims c JOIN dim_date dd ON dd.date_key=c.date_key WHERE dd.year_month=d.year_month) AS claims_paid
FROM fact_premiums p JOIN dim_date d ON d.date_key=p.date_key
GROUP BY d.year_month ORDER BY d.year_month;
-- 6) Provider ranking by cost, denial rate, settlement
SELECT pr.provider_name, COUNT(*) AS claims, SUM(c.paid_amount) AS paid_amount,
  ROUND(AVG(c.paid_amount),2) AS avg_paid_per_claim,
  ROUND(100.0*SUM(CASE WHEN c.status='Denied' THEN 1 ELSE 0 END)/COUNT(*),2) AS denial_rate_pct,
  ROUND(AVG(c.settlement_days),2) AS avg_settlement_days
FROM fact_claims c JOIN dim_provider pr ON pr.provider_id=c.provider_id
GROUP BY pr.provider_name ORDER BY paid_amount DESC LIMIT 10;
-- 7) Claims by type / diagnosis / denial reason
SELECT claim_type, COUNT(*) claims, SUM(paid_amount) paid FROM fact_claims GROUP BY claim_type ORDER BY paid DESC;
SELECT diagnosis_code, COUNT(*) claims, SUM(paid_amount) paid FROM fact_claims GROUP BY diagnosis_code ORDER BY paid DESC LIMIT 10;
SELECT denial_reason, COUNT(*) denied FROM fact_claims WHERE status='Denied' GROUP BY denial_reason ORDER BY denied DESC;
-- 8) High-cost members (top 20) + repeat claimants
SELECT member_id, COUNT(*) claims, SUM(paid_amount) total_paid
FROM fact_claims GROUP BY member_id ORDER BY total_paid DESC LIMIT 20;
-- 9) Utilization + claims per 1,000 members
SELECT ROUND(100.0*COUNT(DISTINCT member_id)/(SELECT COUNT(*) FROM dim_member),2) AS utilization_rate_pct,
  ROUND(1000.0*COUNT(*)/(SELECT COUNT(*) FROM dim_member),2) AS claims_per_1000_members FROM fact_claims;
-- 10) Retention, chronic prevalence, fraud flags, length of stay
SELECT ROUND(100.0*AVG(renewed_flag),2) AS retention_rate_pct FROM dim_policy;
SELECT ROUND(100.0*AVG(diabetes_flag),2) diabetes_pct, ROUND(100.0*AVG(hypertension_flag),2) hypertension_pct,
  ROUND(100.0*AVG(asthma_flag),2) asthma_pct, ROUND(100.0*AVG(heart_disease_flag),2) heart_disease_pct FROM dim_member;
SELECT SUM(fraud_flag) AS flagged_claims, ROUND(AVG(NULLIF(length_of_stay_days,0)),2) AS avg_length_of_stay FROM fact_claims;

#!/usr/bin/env python3
"""
Healthcare Insurance ETL pipeline (portfolio project — sample data only).

Ingests claims / members / policies-premiums / providers from CSV or Excel,
normalizes English + Arabic headers, cleans and de-duplicates, runs
data-quality checks, loads a SQLite star schema, and exports KPIs.

Usage:
  python etl/pipeline.py --input-dir powerbi/sample-data --db out/healthcare.db --kpi-out out/kpis.json
  python etl/pipeline.py --input-dir data/templates --db out/test.db
Excel (.xlsx) input needs openpyxl (pip install openpyxl); CSV needs only stdlib.
"""
import argparse, csv, json, re, sqlite3, sys
from datetime import date, datetime
from pathlib import Path

HEADER_MAP = {
    # canonical: accepted English/Arabic synonyms (lower-cased, trimmed)
    "claim_id": ["claim_id","claim id","رقم المطالبة"], "member_id": ["member_id","member id","رقم العضو"],
    "policy_id": ["policy_id","policy id","رقم الوثيقة"], "provider_id": ["provider_id","provider id"],
    "provider_name": ["provider_name","provider","hospital","المستشفى","مقدم الخدمة"],
    "diagnosis_code": ["diagnosis_code","icd","icd-10","كود التشخيص"],
    "diagnosis_name": ["diagnosis_name","diagnosis","التشخيص"],
    "claim_type": ["claim_type","claim type","نوع المطالبة"], "status": ["status","claim status","الحالة"],
    "claimed_amount": ["claimed_amount","claim amount","claimed","قيمة المطالبة"],
    "approved_amount": ["approved_amount","approved amount","المبلغ المعتمد"],
    "paid_amount": ["paid_amount","paid amount","paid","المبلغ المدفوع"],
    "submission_date": ["submission_date","submission date","تاريخ التقديم"],
    "settlement_date": ["settlement_date","settlement date","تاريخ التسوية"],
    "denial_reason": ["denial_reason","denial reason","سبب الرفض"],
    "length_of_stay_days": ["length_of_stay_days","length of stay","مدة الإقامة"],
    "emergency_flag": ["emergency_flag","emergency","طوارئ"], "fraud_flag": ["fraud_flag","fraud","احتيال"],
    "gender": ["gender","sex","الجنس"], "age": ["age","العمر"], "age_group": ["age_group","age group","الفئة العمرية"],
    "region": ["region","المنطقة"], "city": ["city","المدينة"], "plan_type": ["plan_type","plan","الخطة"],
    "diabetes_flag": ["diabetes_flag","diabetes","السكري"], "hypertension_flag": ["hypertension_flag","hypertension","الضغط"],
    "asthma_flag": ["asthma_flag","asthma","الربو"], "heart_disease_flag": ["heart_disease_flag","heart disease","أمراض القلب"],
    "enrollment_date": ["enrollment_date","enrollment date"], "member_status": ["member_status","member status"],
    "policy_start_date": ["policy_start_date","policy start"], "policy_end_date": ["policy_end_date","policy end"],
    "policy_status": ["policy_status","policy status"], "renewed_flag": ["renewed_flag","renewed","التجديد"],
    "premium_month": ["premium_month","premium month","شهر القسط"],
    "premium_amount": ["premium_amount","premium","القسط"], "collected_amount": ["collected_amount","collected","المحصل"],
    "payment_status": ["payment_status","payment status"], "provider_type": ["provider_type","provider type"],
    "network_status": ["network_status","network status"],
}
SYN = {s: canon for canon, syns in HEADER_MAP.items() for s in syns}
STATUS_MAP = {"approved":"Approved","معتمدة":"Approved","مقبولة":"Approved","denied":"Denied","مرفوضة":"Denied",
              "pending":"Pending","قيد المعالجة":"Pending","paid":"Approved"}
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩","0123456789")

def norm_header(h): return SYN.get(str(h).strip().lower().translate(AR_DIGITS), str(h).strip().lower().replace(" ","_"))
def to_float(v):
    if v in (None,""): return 0.0
    try: return float(re.sub(r"[^0-9.\-]","",str(v).translate(AR_DIGITS).replace(",","")) or 0)
    except ValueError: return 0.0
def to_int(v):
    try: return int(to_float(v))
    except Exception: return 0
def to_date(v):
    if v in (None,""): return None
    if isinstance(v, datetime): return v.date()
    if isinstance(v, date): return v
    s=str(v).strip().translate(AR_DIGITS)[:10]
    for fmt in ("%Y-%m-%d","%d/%m/%Y","%m/%d/%Y","%Y/%m/%d"):
        try: return datetime.strptime(s,fmt).date()
        except ValueError: pass
    return None
def read_rows(path):
    if path.suffix.lower() in (".xlsx",".xls"):
        from openpyxl import load_workbook  # optional dependency
        ws=load_workbook(path,read_only=True,data_only=True).active
        rows=list(ws.iter_rows(values_only=True)); head=[norm_header(h) for h in rows[0]]
        return [dict(zip(head,r)) for r in rows[1:] if any(x is not None for x in r)]
    with open(path,newline="",encoding="utf-8-sig") as f:
        return [{norm_header(k):v for k,v in r.items()} for r in csv.DictReader(f)]
def find_file(folder, *stems):
    for p in sorted(Path(folder).iterdir()):
        if p.suffix.lower() in (".csv",".xlsx",".xls") and any(s in p.stem.lower() for s in stems): return p
    return None
def dedup(rows,key,report,name):
    seen,out=set(),[]
    for r in rows:
        k=str(r.get(key,""))
        if k and k in seen: report["duplicates_removed"][name]=report["duplicates_removed"].get(name,0)+1; continue
        seen.add(k); out.append(r)
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--input-dir",required=True)
    ap.add_argument("--db",default="out/healthcare.db"); ap.add_argument("--kpi-out",default="")
    ap.add_argument("--schema",default=str(Path(__file__).resolve().parent.parent/"sql"/"schema.sql"))
    a=ap.parse_args(); report={"files":{},"duplicates_removed":{},"issues":[]}
    data={}
    for name,stems in [("claims",("claims",)),("members",("members",)),("policies",("policies",)),("providers",("providers",))]:
        p=find_file(a.input_dir,*stems)
        data[name]=read_rows(p) if p else []; report["files"][name]=str(p) if p else None
    claims=dedup(data["claims"],"claim_id",report,"claims"); members=dedup(data["members"],"member_id",report,"members")
    providers=dedup(data["providers"],"provider_id",report,"providers"); policies=data["policies"]
    # derive providers from claims when no provider file
    if not providers:
        providers=[{"provider_id":c.get("provider_id") or c.get("provider_name"),"provider_name":c.get("provider_name"),"region":c.get("region")} for c in claims]
        providers=dedup([p for p in providers if p["provider_id"]],"provider_id",report,"providers")
    db=Path(a.db); db.parent.mkdir(parents=True,exist_ok=True)
    if db.exists(): db.unlink()
    con=sqlite3.connect(db); con.executescript(Path(a.schema).read_text(encoding="utf-8"))
    dates=set()
    def date_key(d):
        if not d: return None
        k=int(d.strftime("%Y%m%d"))
        if k not in dates:
            dates.add(k); con.execute("INSERT OR IGNORE INTO dim_date VALUES (?,?,?,?,?,?,?)",
                (k,d.isoformat(),d.year,(d.month-1)//3+1,d.month,d.strftime("%B"),d.strftime("%Y-%m")))
        return k
    for m in members:
        con.execute("INSERT OR REPLACE INTO dim_member VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (m.get("member_id"),m.get("gender"),to_int(m.get("age")),m.get("age_group"),m.get("region"),m.get("city"),m.get("plan_type"),
             to_int(m.get("diabetes_flag")),to_int(m.get("hypertension_flag")),to_int(m.get("asthma_flag")),to_int(m.get("heart_disease_flag")),
             (to_date(m.get("enrollment_date")) or "").isoformat() if to_date(m.get("enrollment_date")) else None,m.get("member_status")))
    for p in providers:
        con.execute("INSERT OR REPLACE INTO dim_provider VALUES (?,?,?,?,?,?)",
            (p.get("provider_id"),p.get("provider_name") or p.get("provider_id"),p.get("provider_type"),p.get("region"),p.get("city"),p.get("network_status")))
    seen_pol=set()
    for i,p in enumerate(policies):
        if p.get("member_id"):
            con.execute("INSERT OR IGNORE INTO dim_member (member_id,plan_type) VALUES (?,?)",(p["member_id"],p.get("plan_type")))
        if p.get("policy_id") not in seen_pol:
            seen_pol.add(p.get("policy_id"))
            con.execute("INSERT OR REPLACE INTO dim_policy VALUES (?,?,?,?,?,?,?)",
                (p.get("policy_id"),p.get("member_id"),p.get("plan_type"),str(to_date(p.get("policy_start_date")) or ""),str(to_date(p.get("policy_end_date")) or ""),p.get("policy_status"),to_int(p.get("renewed_flag"))))
        pm=to_date(p.get("premium_month"))
        con.execute("INSERT OR REPLACE INTO fact_premiums VALUES (?,?,?,?,?,?,?)",
            (f"{p.get('policy_id')}-{pm}",date_key(pm),p.get("member_id"),p.get("policy_id"),to_float(p.get("premium_amount")),to_float(p.get("collected_amount")),p.get("payment_status")))
    for c in claims:
        sub,setl=to_date(c.get("submission_date")),to_date(c.get("settlement_date"))
        # orphan keys: create stub dimension rows so facts never fail to load; count them
        if c.get("member_id") and not con.execute("SELECT 1 FROM dim_member WHERE member_id=?",(c["member_id"],)).fetchone():
            con.execute("INSERT OR IGNORE INTO dim_member (member_id,gender,age,region,plan_type) VALUES (?,?,?,?,?)",
                        (c["member_id"],c.get("gender"),to_int(c.get("age")),c.get("region"),c.get("plan_type")))
            report["issues"].append(f"orphan member_id stub created: {c['member_id']}")
        if c.get("policy_id"):
            con.execute("INSERT OR IGNORE INTO dim_policy (policy_id,member_id,plan_type) VALUES (?,?,?)",
                        (c["policy_id"],c.get("member_id"),c.get("plan_type")))
        prov_id=c.get("provider_id") or c.get("provider_name")
        if prov_id:
            con.execute("INSERT OR IGNORE INTO dim_provider (provider_id,provider_name,region) VALUES (?,?,?)",
                        (prov_id,c.get("provider_name") or prov_id,c.get("region")))
        if c.get("diagnosis_code"):
            con.execute("INSERT OR IGNORE INTO dim_diagnosis VALUES (?,?,?,?)",(c["diagnosis_code"],c.get("diagnosis_name"),"",0))
        status=STATUS_MAP.get(str(c.get("status","")).strip().lower(),str(c.get("status","")).strip().title() or "Pending")
        if to_float(c.get("paid_amount"))<0: report["issues"].append(f"negative paid_amount: {c.get('claim_id')}")
        con.execute("INSERT OR REPLACE INTO fact_claims VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (c.get("claim_id"),date_key(sub),c.get("member_id"),c.get("policy_id"),c.get("provider_id") or c.get("provider_name"),c.get("diagnosis_code"),
             c.get("claim_type"),status,to_float(c.get("claimed_amount")),to_float(c.get("approved_amount")),to_float(c.get("paid_amount")),
             str(sub or ""),str(setl or ""),(setl-sub).days if sub and setl else None,c.get("denial_reason"),
             to_int(c.get("length_of_stay_days")),to_int(c.get("emergency_flag")),to_int(c.get("fraud_flag"))))
    con.commit()
    q=lambda sql: con.execute(sql).fetchone()[0]
    premium=q("SELECT COALESCE(SUM(premium_amount),0) FROM fact_premiums"); paid=q("SELECT COALESCE(SUM(paid_amount),0) FROM fact_claims")
    total=q("SELECT COUNT(*) FROM fact_claims")
    kpis={"total_premium":round(premium,2),"total_claims_paid":round(paid,2),
      "medical_loss_ratio_pct":round(100*paid/premium,2) if premium else None,
      "total_claims":total,
      "approval_rate_pct":round(100*q("SELECT COUNT(*) FROM fact_claims WHERE status='Approved'")/total,2) if total else None,
      "denial_rate_pct":round(100*q("SELECT COUNT(*) FROM fact_claims WHERE status='Denied'")/total,2) if total else None,
      "avg_settlement_days":q("SELECT ROUND(AVG(settlement_days),2) FROM fact_claims WHERE settlement_days IS NOT NULL"),
      "members":q("SELECT COUNT(*) FROM dim_member"),"providers":q("SELECT COUNT(*) FROM dim_provider")}
    report["rows_loaded"]={"claims":total,"members":kpis["members"],"providers":kpis["providers"],"premium_rows":q("SELECT COUNT(*) FROM fact_premiums")}
    report["kpis"]=kpis; con.close()
    print(json.dumps(report,indent=2,ensure_ascii=False))
    if a.kpi_out:
        Path(a.kpi_out).parent.mkdir(parents=True,exist_ok=True)
        Path(a.kpi_out).write_text(json.dumps({"kpis":kpis,"data_quality":report},indent=2,ensure_ascii=False),encoding="utf-8")
    return 0
if __name__=="__main__": sys.exit(main())

"""
European EV Charging Market Intelligence & Expansion Opportunity Model
Independent portfolio project aligned to IONITY Market & Business Intelligence.

Inputs:
- data/processed/bev_phev_fleet_history.csv
- data/processed/charging_points_history.csv

Outputs:
- outputs/market_intelligence_scored.csv
- outputs/model_metrics.json
- data/processed/market_intelligence.db

The model is for portfolio/analytical demonstration only.
"""

from pathlib import Path
from collections import defaultdict
import csv, math, json, sqlite3
import numpy as np

from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_percentage_error, mean_absolute_error, r2_score

ROOT = Path(__file__).resolve().parents[1]
FLEET_CSV = ROOT / "data/processed/bev_phev_fleet_history.csv"
CHARGE_CSV = ROOT / "data/processed/charging_points_history.csv"
OUT_CSV = ROOT / "outputs/market_intelligence_scored.csv"
OUT_METRICS = ROOT / "outputs/model_metrics.json"
OUT_DB = ROOT / "data/processed/market_intelligence.db"

def load_data():
    fleet = defaultdict(dict)
    phev = defaultdict(dict)
    fleet_share = defaultdict(dict)
    with FLEET_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            country=r["Country"]; year=int(float(r["Year"])); drive=r["Drive_Train"]
            total=float(r["Total_AF_Fleet"])
            share=r["Percentage_AF_of_Total_Fleet"]
            share=float(share) if share not in ("",None) else None
            if drive=="BEV":
                fleet[country][year]=total
                if share is not None: fleet_share[country][year]=share
            elif drive=="PHEV":
                phev[country][year]=total

    charge=defaultdict(lambda:defaultdict(lambda:defaultdict(float)))
    with CHARGE_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            country=r["Country"]; year=int(float(r["Year"]))
            charge[country][year][r["Category"]] += float(r["Total_Recharging_Points"])
    return fleet,phev,fleet_share,charge

def charge_metrics(charge,country,year):
    cats=charge[country].get(year,{})
    total=sum(cats.values())
    dc=sum(v for k,v in cats.items() if "DC" in k)
    ultra150=sum(v for k,v in cats.items() if "Ultra-fast DC" in k)
    ultra350=sum(v for k,v in cats.items() if "P ≥ 350kW" in k or "P ≥ 350" in k)
    return total,dc,ultra150,ultra350

def percentile(vals,p):
    vals=sorted(v for v in vals if v is not None and math.isfinite(v))
    idx=(len(vals)-1)*p; lo=math.floor(idx); hi=math.ceil(idx)
    if lo==hi: return vals[lo]
    return vals[lo]*(hi-idx)+vals[hi]*(idx-lo)

def build_market_rows(fleet,phev,share,charge):
    rows=[]
    for c in sorted(fleet):
        b24=fleet[c].get(2024); b25=fleet[c].get(2025); b26=fleet[c].get(2026)
        p25=phev[c].get(2025,0); s25=share[c].get(2025)
        p24=charge_metrics(charge,c,2024); p25c=charge_metrics(charge,c,2025); p26=charge_metrics(charge,c,2026)
        growth=(b25/b24-1) if b24 and b25 else None
        ch_growth=(p25c[0]/p24[0]-1) if p24[0] else None
        rows.append({
            "Country":c,"BEV_Stock_2024":b24,"BEV_Stock_2025":b25,"BEV_Stock_Q1_2026":b26,
            "PHEV_Stock_2025":p25,"BEV_Fleet_Share_2025":s25,"BEV_Growth_2024_2025":growth,
            "Public_Points_2024":p24[0],"Public_Points_2025":p25c[0],"Public_Points_May_2026":p26[0],
            "DC_Points_May_2026":p26[1],"UltraFast_150plus_May_2026":p26[2],
            "UltraFast_350plus_May_2026":p26[3],"Charging_Growth_2024_2025":ch_growth,
            "BEVs_per_Public_Point":b26/p26[0] if b26 and p26[0] else None,
            "BEVs_per_150plus_Point":b26/p26[2] if b26 and p26[2] else None,
            "150plus_per_1000_BEVs":p26[2]/b26*1000 if b26 and p26[2] else None,
            "350plus_per_1000_BEVs":p26[3]/b26*1000 if b26 and p26[3] else None,
            "DC_Share_of_Public_Points":p26[1]/p26[0] if p26[0] else None,
        })
    return rows

def norm_clipped(rows,field,log=False,clip_hi=.95):
    vals=[r[field] for r in rows if r[field] is not None and r[field]>=0]
    cap=percentile(vals,clip_hi)
    tv=[math.log1p(min(v,cap)) if log else min(v,cap) for v in vals]
    lo,hi=min(tv),max(tv)
    out={}
    for r in rows:
        v=r[field]
        if v is None: out[r["Country"]]=.5; continue
        t=math.log1p(min(max(v,0),cap)) if log else min(max(v,0),cap)
        out[r["Country"]]=(t-lo)/(hi-lo) if hi>lo else .5
    return out

def score_markets(rows):
    a=norm_clipped(rows,"BEV_Stock_Q1_2026",log=True,clip_hi=1.0)
    b=norm_clipped(rows,"BEV_Growth_2024_2025",clip_hi=.95)
    c=norm_clipped(rows,"BEV_Fleet_Share_2025",clip_hi=.95)
    d=norm_clipped(rows,"BEVs_per_150plus_Point",clip_hi=.90)
    e=norm_clipped(rows,"BEVs_per_Public_Point",clip_hi=.90)
    f=norm_clipped(rows,"150plus_per_1000_BEVs",clip_hi=.90)
    for r in rows:
        k=r["Country"]
        base=(.35*a[k]+.20*b[k]+.10*c[k]+.20*d[k]+.10*e[k]+.05*(1-f[k]))*100
        scale_gate=min(1.0,math.sqrt((r["BEV_Stock_Q1_2026"] or 0)/100000)) if r["BEV_Stock_Q1_2026"] else 0
        r["Expansion_Opportunity_Score"]=base*(.65+.35*scale_gate)
    rows.sort(key=lambda r:r["Expansion_Opportunity_Score"],reverse=True)
    for i,r in enumerate(rows,1):
        r["Opportunity_Rank"]=i
        r["Priority_Tier"]="A - High Priority" if i<=7 else "B - Attractive" if i<=14 else "C - Monitor" if i<=21 else "D - Niche / Lower Scale"
    return rows

def add_ml_forecast(rows,fleet,share):
    records=[]
    for c in fleet:
        for y in range(2019,2025):
            if y-1 in fleet[c] and y in fleet[c] and y+1 in fleet[c] and y in share[c]:
                s0,s1,s2=fleet[c][y-1],fleet[c][y],fleet[c][y+1]
                records.append([c,y,math.log1p(s1),s1/s0-1,share[c][y],s2/s1-1])

    Xtr=[]; ytr=[]; Xte=[]; yte=[]; stocks=[]
    for c,y,ls,g,sh,tg in records:
        x=[c,y,ls,g,sh]
        if y==2024: Xte.append(x); yte.append(tg); stocks.append(fleet[c][2024])
        elif y<2024: Xtr.append(x); ytr.append(tg)

    prep=ColumnTransformer([("country",OneHotEncoder(handle_unknown="ignore"),[0]),("num",StandardScaler(),[1,2,3,4])])
    model=GradientBoostingRegressor(random_state=42,n_estimators=200,max_depth=3,learning_rate=.03,loss="huber")
    pipe=Pipeline([("prep",prep),("model",model)])
    pipe.fit(Xtr,ytr)
    pg=np.clip(pipe.predict(Xte),-.05,1.20)
    pred=np.array(stocks)*(1+pg)
    actual=np.array([fleet[c][2025] for c,y,ls,g,sh,tg in records if y==2024])
    metrics={
        "holdout_mape":float(mean_absolute_percentage_error(actual,pred)),
        "holdout_mae_bevs":float(mean_absolute_error(actual,pred)),
        "holdout_r2":float(r2_score(actual,pred))
    }

    Xall=[]; yall=[]
    for c,y,ls,g,sh,tg in records:
        if y<=2024: Xall.append([c,y,ls,g,sh]); yall.append(tg)
    pipe.fit(Xall,yall)

    for r in rows:
        c=r["Country"]; s25=fleet[c].get(2025); s24=fleet[c].get(2024); sh=share[c].get(2025)
        if s25 and s24 and sh is not None:
            g=s25/s24-1
            predg=float(pipe.predict([[c,2025,math.log1p(s25),g,sh]])[0])
            predg=max(-.05,min(1.20,predg))
            r["ML_Forecast_BEV_Stock_End_2026"]=s25*(1+predg)
            r["Forecast_Growth_2025_2026"]=predg
    return rows,metrics

def save_outputs(rows,metrics):
    OUT_CSV.parent.mkdir(parents=True,exist_ok=True)
    fields=list(rows[0].keys())
    with OUT_CSV.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    OUT_METRICS.write_text(json.dumps(metrics,indent=2),encoding="utf-8")

    conn=sqlite3.connect(OUT_DB); cur=conn.cursor()
    cur.execute("DROP TABLE IF EXISTS market_intelligence")
    cur.execute("""CREATE TABLE market_intelligence (
        opportunity_rank INTEGER,
        priority_tier TEXT,
        country TEXT PRIMARY KEY,
        opportunity_score REAL,
        bev_stock_2024 REAL,
        bev_stock_2025 REAL,
        bev_stock_q1_2026 REAL,
        phev_stock_2025 REAL,
        bev_fleet_share_2025 REAL,
        bev_growth_2024_2025 REAL,
        public_points_2024 REAL,
        public_points_2025 REAL,
        public_points_may_2026 REAL,
        dc_points_may_2026 REAL,
        ultrafast_150plus_may_2026 REAL,
        ultrafast_350plus_may_2026 REAL,
        charging_growth_2024_2025 REAL,
        bevs_per_public_point REAL,
        bevs_per_150plus_point REAL,
        ultrafast_150plus_per_1000_bevs REAL,
        ultrafast_350plus_per_1000_bevs REAL,
        dc_share_of_public_points REAL,
        ml_forecast_bev_stock_end_2026 REAL,
        forecast_growth_2025_2026 REAL
    )""")
    sql="INSERT INTO market_intelligence VALUES (" + ",".join(["?"]*24) + ")"
    for r in rows:
        cur.execute(sql,(
            r["Opportunity_Rank"],r["Priority_Tier"],r["Country"],r["Expansion_Opportunity_Score"],
            r["BEV_Stock_2024"],r["BEV_Stock_2025"],r["BEV_Stock_Q1_2026"],r["PHEV_Stock_2025"],
            r["BEV_Fleet_Share_2025"],r["BEV_Growth_2024_2025"],r["Public_Points_2024"],
            r["Public_Points_2025"],r["Public_Points_May_2026"],r["DC_Points_May_2026"],
            r["UltraFast_150plus_May_2026"],r["UltraFast_350plus_May_2026"],r["Charging_Growth_2024_2025"],
            r["BEVs_per_Public_Point"],r["BEVs_per_150plus_Point"],r["150plus_per_1000_BEVs"],
            r["350plus_per_1000_BEVs"],r["DC_Share_of_Public_Points"],r["ML_Forecast_BEV_Stock_End_2026"],
            r["Forecast_Growth_2025_2026"]
        ))
    conn.commit(); conn.close()

if __name__=="__main__":
    fleet,phev,share,charge=load_data()
    rows=score_markets(build_market_rows(fleet,phev,share,charge))
    rows,metrics=add_ml_forecast(rows,fleet,share)
    save_outputs(rows,metrics)
    print("Top 10 markets:")
    for r in rows[:10]:
        print(r["Opportunity_Rank"],r["Country"],round(r["Expansion_Opportunity_Score"],1))
    print("Backtest MAPE:",round(metrics["holdout_mape"]*100,1),"%")

import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import cached, DATA
H=3_600_000
df=pd.read_csv(os.path.join(DATA,"results.csv")); tr=df[df.status=="trade"].copy()
rows=[]
for _,r in tr.iterrows():
    T=int(r["T"]); m5=cached(r.sym,"5m",T-17*H,T+90*H)
    t=m5.t.to_numpy(); h=m5.h.to_numpy(); l=m5.l.to_numpy(); c=m5.c.to_numpy()
    et=int(r.entry_t); w=(t>=et)&(t<et+72*H); w24=(t>=et)&(t<et+24*H)
    e=r.entry; sl=e*(1-r.dist)
    mfe=h[w].max()/e-1 if w.any() else np.nan; mfe24=h[w24].max()/e-1 if w24.any() else np.nan
    # was SL hit before reaching +X%?
    idx=np.where(w)[0]; hit=None; reach10=False
    for j in idx:
        if l[j]<=sl: hit=j; break
        if h[j]>=e*1.10: reach10=True; break
    # pump from T open: max high in 24h after T vs open at T
    wT=(t>=T)&(t<T+24*H); oT=m5.o.to_numpy()[np.argmax(t>=T)]
    pump24=h[wT].max()/oT-1
    rows.append(dict(ctrl=r.ctrl,R=r.R,dist=r.dist,delay_h=(et-T)/H,mfe=mfe,mfe24=mfe24,mfeR=mfe/r.dist,reach10_before_sl=reach10,pump24=pump24,why=r.why,lev=r.lev))
d=pd.DataFrame(rows); d.to_csv(os.path.join(DATA,"diag.csv"),index=False)
for g,x in d.groupby("ctrl"):
    print("=== ctrl" if g else "=== METODE", len(x))
    print(x[["R","dist","delay_h","mfe","mfe24","mfeR","pump24","lev"]].describe(percentiles=[.25,.5,.75,.9]).round(3).to_string())
    print("fee+slip cost in R median:", round(((0.0012+0.001)/x.dist).median(),3))
    print("reach +10% before SL:", round(x.reach10_before_sl.mean()*100,1),"%")
    print("mfeR>=3:",round((x.mfeR>=3).mean()*100,1),"% mfeR>=5:",round((x.mfeR>=5).mean()*100,1),"%")

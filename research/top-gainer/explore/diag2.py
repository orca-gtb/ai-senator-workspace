import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import cached, DATA
H=3_600_000
df=pd.read_csv(os.path.join(DATA,"results.csv")); tr=df[(df.status=="trade")&(df.ctrl==0)].copy()
out=[]
for _,r in tr.iterrows():
    T=int(r["T"]); m5=cached(r.sym,"5m",T-17*H,T+90*H)
    t=m5.t.to_numpy(); h=m5.h.to_numpy(); l=m5.l.to_numpy()
    e=r.entry; sl=e*(1-r.dist); best=0
    for j in np.where((t>=int(r.entry_t))&(t<int(r.entry_t)+72*H))[0]:
        if l[j]<=sl: break
        best=max(best,h[j]/e-1)
    out.append(best/r.dist)
tr["mfeR_preSL"]=out
d=pd.read_csv(os.path.join(DATA,"diag.csv")); d=d[d.ctrl==0].reset_index(drop=True); tr=tr.reset_index(drop=True)
tr["pump24"]=d.pump24; tr["delay_h"]=d.delay_h
x=tr.mfeR_preSL
print("MFE sebelum SL awal (R): ", {k:round((x>=k).mean()*100,1) for k in [0.5,1,1.5,2,3,5,10]})
print("captured R when mfe_preSL>=3:", round(tr[x>=3].R.mean(),2), "n",(x>=3).sum(), " mean mfe", round(x[x>=3].mean(),1))
print("sl+ exits R dist:", tr[tr.why=="sl+"].R.describe().round(2).to_dict())
# all candidates incl no_trigger: big movers
c=df[df.ctrl==0]
print()
for lo,hi in [(0,1),(1,4),(4,8),(8,17)]:
    s=tr[(tr.delay_h>=lo)&(tr.delay_h<hi)]
    print(f"delay {lo}-{hi}h n={len(s)} exp={s.R.mean():.3f} win={100*(s.R>0).mean():.0f}%")
print()
for lo,hi in [(0,0.1),(0.1,0.2),(0.2,0.4),(0.4,9)]:
    s=tr[(tr.pump24>=lo)&(tr.pump24<hi)]
    print(f"pump24 {lo}-{hi} n={len(s)} exp={s.R.mean():.3f}")
print()
tr["dd"]=pd.to_datetime(tr["T"],unit="ms")
print("per bulan:"); print(tr.groupby(tr.dd.dt.to_period("M")).R.agg(["count","mean","sum"]).round(2).to_string())
print(); print("by rsi4h:"); print(tr.groupby(pd.cut(tr.rsi4h,[0,45,55,65,80])).R.agg(["count","mean"]).round(3).to_string())
print(); print("by rsi5 at entry:"); print(tr.groupby(pd.cut(tr.rsi5,[0,50,55,60,70,100])).R.agg(["count","mean"]).round(3).to_string())
print(); print("by q24 (turnover USDT) quintile:"); print(tr.groupby(pd.qcut(tr.q24,5)).R.agg(["count","mean"]).round(3).to_string())

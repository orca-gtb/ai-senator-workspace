# EKSPLORASI (bukan uji resmi): varian exit pada entry v0 yang sama
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import cached, DATA
from ind import ema
H=3_600_000; FEE,SLIP=0.0006,0.0005; M15=900_000
df=pd.read_csv(os.path.join(DATA,"results.csv")); tr=df[(df.status=="trade")].copy()
def run(r, mode):
    T=int(r["T"]); m5=cached(r.sym,"5m",T-17*H,T+90*H); m15=cached(r.sym,"15m",T-52*H,T+90*H)
    t,h,l,c,o=(m5[k].to_numpy() for k in "thlco")
    t15,c15,l15=m15.t.to_numpy(),m15.c.to_numpy(),m15.l.to_numpy(); f21=ema(c15,21)
    e=r.entry; sl=e*(1-r.dist); N=1/(r.dist+0.0012); ee=e*(1+SLIP); trail=False; x=None
    idx=np.where(t>=int(r.entry_t))[0]
    for j in idx:
        if t[j]>=int(r.entry_t)+(24 if mode=="D" else 72)*H: x=c[j-1]; break
        if l[j]<=sl: x=min(sl,o[j]); break
        if N*(h[j]/ee-1)-N*FEE*2>=1.5: trail=True
        if trail and mode in("A","B"):
            n=12 if mode=="A" else 36
            sl=max(sl,e*1.0022,l[max(0,j-n+1):j+1].min())
        if trail and mode=="C":
            sl=max(sl,e*1.0022)
            k=np.searchsorted(t15,t[j]+300_000-M15,side="right")-1
            if k>0 and t15[k]>=int(r.entry_t) and c15[k]<f21[k]: x=c[j]; break
    if x is None: x=c[idx[-1]]
    return N*(x*(1-SLIP)/ee-1)-N*FEE*2
def st(r):
    r=np.asarray(r); w=r[r>0]; lo=r[r<=0]
    return f"n={len(r)} exp={r.mean():+.3f}R total={r.sum():+.0f}R PF={w.sum()/-lo.sum():.2f} win={100*len(w)/len(r):.0f}%"
for name,sub in [("METODE semua",tr[tr.ctrl==0]),("METODE rsi4h 45-80",tr[(tr.ctrl==0)&(tr.rsi4h>=45)]),("KONTROL",tr[tr.ctrl==1])]:
    print("==",name)
    for m,desc in [("A","v0: trail low 12 bar 5m"),("B","trail low 36 bar 5m (3 jam)"),("C","trail: close 15m < EMA21 15m"),("D","tanpa trail, exit 24 jam")]:
        print(f"  {desc:32s}", st([run(r,m) for _,r in sub.iterrows()]))

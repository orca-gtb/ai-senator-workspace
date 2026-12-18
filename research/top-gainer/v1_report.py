"""Ringkas hasil v1 per kombinasi & grup."""
import os, sys, json, numpy as np, pandas as pd
from bitget import DATA
def stats(r):
    r = np.asarray(r, float)
    if not len(r): return dict(n=0)
    eq = np.cumsum(r); dd = (np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max(); w, lo = r[r > 0], r[r <= 0]
    return dict(n=len(r), win=round(100*len(w)/len(r),1), exp=round(r.mean(),3), total=round(r.sum(),1),
                PF=round(w.sum()/-lo.sum(),2) if lo.sum()<0 else np.inf, maxDD=round(dd,1),
                tanpa_top3=round(r.sum()-np.sort(r)[-3:].sum(),1), best=round(r.max(),1))
def table(df, keys=("G","P","V","A","RS")):
    out = []
    for k, g in df.groupby(list(keys)):
        out.append({**dict(zip(keys, k)), **stats(g.sort_values("entry_t").R)})
    return pd.DataFrame(out)
if __name__ == "__main__":
    tag = sys.argv[1]; df = pd.read_csv(os.path.join(DATA, f"v1_trades_{tag}.csv"))
    for grp in ["long", "short"]:
        t = table(df[df.grp == grp]); c = table(df[df.grp == "ctrl_" + grp])
        t = t.merge(c[["G","P","V","A","RS","n","exp"]], on=["G","P","V","A","RS"], how="left", suffixes=("", "_ctrl"))
        print(f"\n=== {grp.upper()} ({tag}) — top 12 by exp (n>=60)")
        print(t[t.n >= 60].sort_values("exp", ascending=False).head(12).to_string(index=False))
        print(f"semua kombinasi n>=60: {len(t[t.n>=60])}, exp>0: {(t[t.n>=60].exp>0).sum()}")

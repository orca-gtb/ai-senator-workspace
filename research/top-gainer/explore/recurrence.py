"""B6: setelah jadi top gainer hari ini, apakah koin naik lagi di hari-hari minggu yang sama? (candle harian UTC = 07:00 WIB)"""
import os, sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import DATA
D = 86_400_000
metas = [json.load(open(p)) for p in glob.glob(os.path.join(DATA, "meta*.json"))]
syms = {s["symbol"] for m in metas for s in m["symbols"]}
rows = []
for sym in sorted(syms):
    parts = [pd.read_pickle(p) for m in metas for p in [os.path.join(DATA, f"{sym}_1H_{m['start']}_{m['end']}.pkl")] if os.path.exists(p)]
    if not parts: continue
    h = pd.concat(parts).drop_duplicates("t").sort_values("t"); h["d"] = h.t // D
    g = h.groupby("d").agg(o=("o", "first"), hi=("h", "max"), c=("c", "last"), n=("t", "size"), q=("q", "sum"))
    g = g[g.n == 24]
    if len(g) < 10: continue
    g = g.reindex(range(g.index.min(), g.index.max() + 1))
    g["ret"] = g.c / g.o - 1; g["hiret"] = g.hi / g.o - 1; g["sym"] = sym
    for k in range(1, 8): g[f"hi{k}"] = g.hiret.shift(-k)
    g["fwd7"] = g.c.shift(-7) / g.c - 1
    rows.append(g.reset_index())
df = pd.concat(rows, ignore_index=True).dropna(subset=["ret", "hi7"])
df["rank"] = df.groupby("d").ret.rank(ascending=False)
nxt = df[[f"hi{k}" for k in range(1, 8)]]
def summ(m, name):
    s = df[m]; x = nxt[m]
    print(f"{name:42s} n={len(s):6d} | P(ada hari +10% intraday dlm 7 hr)={100*(x>=0.10).any(axis=1).mean():5.1f}% | P(+20%)={100*(x>=0.20).any(axis=1).mean():5.1f}% | P(+40%)={100*(x>=0.40).any(axis=1).mean():5.1f}% | median close 7hr={100*s.fwd7.median():+.1f}% | rata2 hari +10%={((x>=0.10).sum(axis=1)).mean():.2f}")
print("Periode:", pd.to_datetime(df.d.min()*D, unit="ms").date(), "->", pd.to_datetime(df.d.max()*D, unit="ms").date(), "| koin:", df.sym.nunique())
summ(df.ret > -9, "Semua koin-hari (pembanding)")
summ(df.ret.between(-0.03, 0.05), "Hari biasa (-3%..+5%)")
summ(df.ret >= 0.20, "Top gainer: naik >= 20% hari itu")
summ(df.ret >= 0.40, "Top gainer: naik >= 40% hari itu")
summ(df["rank"] <= 5, "Top 5 gainer hari itu")
summ((df["rank"] <= 5) & (df.hiret >= 0.40) & (df.ret < 0.15), "Top5, sempat +40% tapi tutup < +15%")

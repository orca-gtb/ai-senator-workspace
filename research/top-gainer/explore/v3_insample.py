"""Eksplorasi in-sample v3 (aturan Nanda) di 3 periode yang sudah terpakai (Apr-Des 2026). TIDAK menyentuh periode v3."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import DATA
from v1_report import stats
from regime import regime_at, btc4h
from v3_feat import features
KEYS = ["G", "P", "V", "A", "RS"]

def load():
    out = []
    for tag in ["disc", "fresh", "oos"]:
        df = pd.read_csv(os.path.join(DATA, f"v1_trades_{tag}.csv")); df["per"] = tag
        u = df[["sym", "T", "entry_t"]].drop_duplicates().reset_index(drop=True)
        f = features(u, tag); u = pd.concat([u, f], axis=1)
        out.append(df.merge(u, on=["sym", "T", "entry_t"], how="left")); print("fitur", tag, len(u), flush=True)
    df = pd.concat(out, ignore_index=True)
    df["side"] = np.where(df.grp.str.endswith("long"), 1, -1); df["btc"] = regime_at(df.entry_t.to_numpy(), btc4h())
    return df

def report(sub, name):
    print(f"\n##### {name}")
    for side in ["long", "short"]:
        rows = []
        for k, g in sub[sub.grp == side].groupby(KEYS):
            s = stats(g.sort_values("entry_t").R); c = sub[sub.grp == "ctrl_" + side]
            for kk, v in zip(KEYS, k): c = c[(c[kk] - v).abs() < 1e-9]
            s["ctrl"] = stats(c.R).get("exp")
            for p in ["disc", "fresh", "oos"]: s[p] = round(g[g.per == p].R.mean(), 3); s["n_" + p] = int((g.per == p).sum())
            rows.append({**dict(zip(KEYS, k)), **s})
        t = pd.DataFrame(rows); t = t[t.n >= 60].sort_values("exp", ascending=False)
        print(f"-- {side}: {len(t)} kombinasi n>=60, exp>0: {(t.exp>0).sum()}, positif di 3 periode: {((t.disc>0)&(t.fresh>0)&(t.oos>0)).sum()}")
        print(t.head(6).drop(columns=["best"]).to_string(index=False))

if __name__ == "__main__":
    p = os.path.join(DATA, "v3_insample.pkl")
    df = pd.read_pickle(p) if os.path.exists(p) else load(); df.to_pickle(p)
    al = (df.a4 == df.side) & (df.a1 == df.side) & (df.a15 == df.side)
    report(df, "tanpa filter")
    report(df[al], "V3a: selaras EMA200 4H+1H+15m")
    report(df[al & (df.st == df.side)], "V3b: selaras + struktur 1H (HH/HL | LH/LL)")
    report(df[al & (df.btc == df.side)], "V3a + filter BTC")
    report(df[(df.a1 == df.side) & (df.a15 == df.side)], "1H+15m saja (tanpa 4H)")

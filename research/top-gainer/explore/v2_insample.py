"""Eksplorasi in-sample v2 (disc + fresh, Jul-Des 2026). TIDAK menyentuh periode oos."""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import DATA
from v1_report import stats
from regime import regime_at, btc4h
from ind import ema, resample
H = 3_600_000; KEYS = ["G", "P", "V", "A", "RS"]

def load():
    h4 = btc4h(); out = []
    for tag in ["disc", "fresh"]:
        df = pd.read_csv(os.path.join(DATA, f"v1_trades_{tag}.csv")); df["per"] = tag; out.append(df)
    df = pd.concat(out, ignore_index=True)
    df["btc"] = regime_at(df.entry_t.to_numpy(), h4)
    df["side"] = np.where(df.grp.str.endswith("long"), 1, -1)
    return df

def coin4h(df):
    """Trend koin sendiri: close 4H vs EMA200 4H (bar selesai) saat entry."""
    res = np.zeros(len(df), int)
    for tag, sub in df.groupby("per"):
        m = json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))
        for sym, g in sub.groupby("sym"):
            p = os.path.join(DATA, f"{sym}_1H_{m['start']}_{m['end']}.pkl")
            if not os.path.exists(p): continue
            h4 = resample(pd.read_pickle(p), 4 * H); t = h4.t.to_numpy(); e = ema(h4.c.to_numpy(), 200); c = h4.c.to_numpy()
            k = np.searchsorted(t, g.entry_t.to_numpy() - 4 * H, side="right") - 1
            # 1H meta berakhir di END; trade sesudahnya pakai bar terakhir yg ada (maks 17 jam selisih)
            res[g.index] = np.where(k >= 200, np.where(c[np.clip(k, 0, None)] > e[np.clip(k, 0, None)], 1, -1), 0)
    return res

def cap(df, K):
    if not K: return df
    df = df.sort_values("entry_t")
    return df.groupby(["grp", "per", "day"] + KEYS, group_keys=False).head(K)

if __name__ == "__main__":
    df = load(); df["coin"] = coin4h(df)
    df.to_pickle(os.path.join(DATA, "v2_insample.pkl"))
    for name, f in [("tanpa filter", lambda d: d), ("BTC searah", lambda d: d[d.btc == d.side]),
                    ("BTC+koin searah", lambda d: d[(d.btc == d.side) & (d.coin == d.side)])]:
        for K in [0, 3]:
            sub = cap(f(df), K); print(f"\n##### {name} | cap/hari={K or '∞'}")
            for side in ["long", "short"]:
                rows = []
                for k, g in sub[sub.grp == side].groupby(KEYS):
                    s = stats(g.sort_values("entry_t").R); c = sub[(sub.grp == "ctrl_" + side)]
                    for kk, v in zip(KEYS, k): c = c[(c[kk] - v).abs() < 1e-9]
                    s["ctrl"] = stats(c.R).get("exp"); s["disc"] = round(g[g.per == "disc"].R.mean(), 3); s["fresh"] = round(g[g.per == "fresh"].R.mean(), 3)
                    s["n_d"], s["n_f"] = (g.per == "disc").sum(), (g.per == "fresh").sum()
                    rows.append({**dict(zip(KEYS, k)), **s})
                t = pd.DataFrame(rows); t = t[t.n >= 60].sort_values("exp", ascending=False)
                print(f"-- {side}: {len(t)} kombinasi n>=60, exp>0: {(t.exp>0).sum()}")
                print(t.head(5).to_string(index=False))

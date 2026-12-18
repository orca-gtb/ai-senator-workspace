"""Evaluasi v2 di periode uji (oos) sesuai PREREG_v2. Jalankan sekali setelah: python3 v1.py sim oos '<combos>'."""
import os, json, numpy as np, pandas as pd
from bitget import DATA
from v1_report import stats
from v1_eval import sel, checks
from regime import regime_at, btc4h
from ind import ema, resample
H = 3_600_000
PICK = {"long": (0.015, 20, 2.5, 0, 1), "short": (0.015, 20, 1.5, 1, 1)}

def coin_trend(df, tag):
    m = json.load(open(os.path.join(DATA, f"meta_{tag}.json"))); res = np.zeros(len(df), int)
    for sym, g in df.groupby("sym"):
        p = os.path.join(DATA, f"{sym}_1H_{m['start']}_{m['end']}.pkl")
        if not os.path.exists(p): continue
        h4 = resample(pd.read_pickle(p), 4 * H); t, c = h4.t.to_numpy(), h4.c.to_numpy(); e = ema(c, 200)
        k = np.searchsorted(t, g.entry_t.to_numpy() - 4 * H, side="right") - 1; kk = np.clip(k, 0, None)
        res[df.index.get_indexer(g.index)] = np.where(k >= 200, np.where(c[kk] > e[kk], 1, -1), 0)
    return res

def verdict(df, side, combo, label):
    t, c = sel(df, side, combo), sel(df, "ctrl_" + side, combo)
    s, sc = stats(t.R), stats(c.R); ck = checks(s, sc); ok = all(ck.values())
    print(f"\n=== {label} {side.upper()} {combo} -> {'LOLOS' if ok else 'GAGAL'}")
    print("strategi:", s); print("kontrol :", sc)
    for k, v in ck.items(): print(f"  {'OK ' if v else 'X  '} {k}")
    if len(t):
        print(t.groupby("bulan").R.agg(["count", "mean", "sum"]).round(2).to_string()); print("exit:", t.why.value_counts().to_dict())
    return dict(combo=combo, stats=s, ctrl=sc, checks=ck, lolos=ok)

if __name__ == "__main__":
    df = pd.read_csv(os.path.join(DATA, "v1_trades_oos.csv")).reset_index(drop=True)
    df["bulan"] = pd.to_datetime(df.entry_t, unit="ms").dt.strftime("%Y-%m")
    df["side"] = np.where(df.grp.str.endswith("long"), 1, -1)
    df["btc"] = regime_at(df.entry_t.to_numpy(), btc4h()); df["coin"] = coin_trend(df, "oos")
    B = df[df.btc == df.side]
    out = {s: verdict(B, s, c, "V2 (UTAMA, filter BTC)") for s, c in PICK.items()}
    print("\n\n######## SEKUNDER (tidak menentukan vonis)")
    C = B[B.coin == B.side]
    for s, c in PICK.items(): verdict(C, s, c, "Varian C (BTC + koin)")
    for s, c in PICK.items(): verdict(df, s, c, "Tanpa filter (v1 aturan)")
    json.dump(out, open(os.path.join(DATA, "v2_eval_oos.json"), "w"), indent=1, default=str)

"""Evaluasi v1 di periode segar (fresh) sesuai PREREG_v1: satu kombinasi per arah, dipilih dari discovery."""
import os, json, pandas as pd
from bitget import DATA
from v1_report import stats

KEYS = ["G", "P", "V", "A", "RS"]
PICK = {"long": (0.015, 40, 2.5, 1, 1), "short": (0.005, 20, 2.5, 0, 1)}          # pilihan pre-registered
ALT = {"short": [(0.015, 40, 1.5, 0, 0), (0.015, 20, 1.5, 1, 1)]}                 # sekunder, BUKAN pilihan resmi

def sel(df, grp, combo):
    m = df.grp == grp
    for k, v in zip(KEYS, combo): m &= (df[k] - v).abs() < 1e-9
    return df[m].sort_values("entry_t")

def checks(s, c):
    return {"n>=60": s["n"] >= 60, "exp>0.10R": s.get("exp", -9) > 0.10, "PF>=1.2": s.get("PF", 0) >= 1.2,
            "maxDD<=20R": s.get("maxDD", 99) <= 20, "tanpa_top3>0": s.get("tanpa_top3", -1) > 0,
            "> kontrol": s.get("exp", -9) > c.get("exp", 9)}

if __name__ == "__main__":
    df = pd.read_csv(os.path.join(DATA, "v1_trades_fresh.csv"))
    df["bulan"] = pd.to_datetime(df.entry_t, unit="ms").dt.strftime("%Y-%m")
    out = {}
    for side, combo in PICK.items():
        t, c = sel(df, side, combo), sel(df, "ctrl_" + side, combo)
        s, sc = stats(t.R), stats(c.R); ck = checks(s, sc)
        out[side] = dict(combo=combo, stats=s, ctrl=sc, checks=ck, lolos=all(ck.values()))
        print(f"\n=== {side.upper()} {combo}  -> {'LOLOS' if all(ck.values()) else 'GAGAL'}")
        print("strategi:", s); print("kontrol :", sc)
        for k, v in ck.items(): print(f"  {'OK ' if v else 'X  '} {k}")
        print("per bulan:"); print(t.groupby("bulan").R.agg(["count", "mean", "sum"]).round(2).to_string())
        print("exit:", t.why.value_counts().to_dict())
    for side, combos in ALT.items():
        for combo in combos:
            t, c = sel(df, side, combo), sel(df, "ctrl_" + side, combo)
            print(f"\n--- sekunder {side} {combo}: {stats(t.R)} | kontrol exp {stats(c.R).get('exp')}")
    json.dump(out, open(os.path.join(DATA, "v1_eval_fresh.json"), "w"), indent=1, default=str)

"""PREREG_v7: konfirmasi lebar pasar (pemicu ke-3+) + batas 2 posisi, modul SHORT-bear. Uji SEKALI di blok v4.
  python3 v7_breadth.py test
"""
import json, os, sys
import pandas as pd
from bitget import DATA
from v4_cap_exit import VARIANTS, cap_filter, summary, trades

H = 3_600_000

def with_rank(g):
    g = g.sort_values(["entry_t", "sym"]).copy()
    g["rank"] = g.groupby("T").cumcount() + 1           # urutan pemicu valid dalam hari kandidat
    g["lag"] = (g.entry_t - g["T"]) / H
    return g

def evaluate(x):
    x = with_rank(x)
    b3 = x[x["rank"] >= 3]
    rows = {
        "B3 cap2 (PRIMER)": summary(cap_filter(b3, 2)),
        "basis cap2": summary(cap_filter(x, 2)),
        "B3+W8 cap2": summary(cap_filter(b3[b3.lag <= 8], 2)),
        "B3 tanpa batas": summary(b3),
        "basis tanpa batas": summary(x),
    }
    s, base = rows["B3 cap2 (PRIMER)"], rows["basis cap2"]
    ck = {"n>=60": s.get("n", 0) >= 60, "exp>0.10": s.get("exp", -9) > 0.10, "PF>=1.2": s.get("PF", 0) >= 1.2,
          "maxDD<=20": s.get("maxDD", 99) <= 20, "tanpa_top3>0": s.get("tanpa_top3", -1) > 0,
          "exp>basis_cap2": s.get("exp", -9) > base.get("exp", 9)}
    other = all(v for k, v in ck.items() if k != "n>=60")
    v = "LOLOS" if all(ck.values()) else ("INDIKATIF" if other and s.get("n", 0) >= 30 else
                                          ("BELUM CUKUP DATA" if s.get("n", 0) < 30 else "GAGAL"))
    return {"vonis": v, "cek": ck, "hasil": rows}

if __name__ == "__main__":
    if sys.argv[1] != "test": sys.exit(__doc__)
    out = os.path.join(DATA, "v7_test.json")
    if os.path.exists(out): sys.exit("v7_test.json sudah ada: uji hanya boleh dijalankan SEKALI.")
    p = os.path.join(DATA, "v4_trades_x1.pkl")
    if not os.path.exists(p): trades("v4", {"X1": VARIANTS["X1"]}).to_pickle(p)
    df = pd.read_pickle(p)
    res = evaluate(df[(df.grp == "short") & (df["var"] == "X1")])
    print(json.dumps(res, indent=1, default=str)); json.dump(res, open(out, "w"), indent=1, default=str)

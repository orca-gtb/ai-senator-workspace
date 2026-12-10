"""Metrik sesuai PREREG v0. Cetak tabel markdown."""
import os, sys, numpy as np, pandas as pd
from bitget import DATA
df = pd.read_csv(os.path.join(DATA, sys.argv[1] if len(sys.argv) > 1 else "results.csv"))
SPLIT = 50
def stats(t):
    if not len(t): return {"n": 0}
    r = t.sort_values("entry_t").R.to_numpy(); eq = np.cumsum(r); dd = (np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max()
    w, lo = r[r > 0], r[r <= 0]
    top3 = np.sort(r)[-3:].sum() if len(r) >= 3 else r.sum()
    return {"n": len(r), "win%": round(100 * len(w) / len(r), 1), "exp_R": round(r.mean(), 3), "total_R": round(r.sum(), 1),
            "PF": round(w.sum() / -lo.sum(), 2) if lo.sum() < 0 else float("inf"), "maxDD_R": round(dd, 1),
            "tanpa_top3": round(r.sum() - top3, 1), "best_R": round(r.max(), 1), ">=5R": int((r >= 5).sum()), ">=10R": int((r >= 10).sum())}
tr = df[df.status == "trade"]
m = tr[tr.ctrl == 0]; c = tr[tr.ctrl == 1]
print("Status kandidat (metode):"); print(df[df.ctrl == 0].status.value_counts().to_string()); print()
rows = {"Metode (semua)": stats(m), "Metode discovery": stats(m[m.day < SPLIT]), "Metode validasi": stats(m[m.day >= SPLIT]),
        "Kontrol acak (semua)": stats(c)}
print(pd.DataFrame(rows).T.to_markdown()); print()
print("Alasan exit (metode):"); print(m.why.value_counts().to_string()); print()
s = stats(m)
if s["n"]:
    checks = [("n >= 100", s["n"] >= 100), ("expectancy > 0.15R", s["exp_R"] > 0.15), ("PF >= 1.3", s["PF"] >= 1.3),
              ("maxDD <= 20R", s["maxDD_R"] <= 20), ("validasi expectancy > 0", stats(m[m.day >= SPLIT]).get("exp_R", -1) > 0),
              ("tanpa top3 > 0", s["tanpa_top3"] > 0), ("metode > kontrol (exp)", s["exp_R"] > stats(c).get("exp_R", 0))]
    for k, v in checks: print(("LOLOS " if v else "GAGAL ") + k)

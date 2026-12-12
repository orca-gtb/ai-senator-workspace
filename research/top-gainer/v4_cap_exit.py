"""v4: batas posisi bersamaan (A) + varian exit (B) untuk modul SHORT-bear. Lihat PREREG_v4.md (dikunci 12 Des 2026).

Urutan (butuh akses api.bitget.com dan cache data/ dari riset v0-v3):
  python3 stage1.py v4 && python3 v1.py fetch v4     # unduh blok uji baru (±29 Nov 2025 - 12 Feb 2026)
  python3 v4_cap_exit.py insample                    # bagian A (4 periode lama) + pemilihan varian B
  python3 v4_cap_exit.py test                        # bagian B, SEKALI di blok v4
"""
import os, sys, json, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "explore"))
from bitget import DATA, _get, PT
from v1 import prep, FEE, SLIP, H
from ind import atr
from v1_report import stats
from v1_eval import checks
from regime import regime_at, END as REG_END
from bitget import cached
from ind import ema, resample
from diag_core import entries

M5 = 300_000
INSAMPLE = ["v3", "oos", "fresh", "disc"]
DAYS = 75
VARIANTS = {"X1": (1.5, 3), "X2": (2.0, 3), "X3": (3.0, 3), "X4": (1.5, 9), "X5": (2.0, 9)}
CAPS = [1, 2, 3, 5, None]

REG_START = 1746057600000  # 1 Mei 2025 UTC: EMA200 4H sudah konvergen sebelum blok v4 (±29 Nov 2025)

def btc4h_long():
    """BTC 4H sejak Mei 2025 (regime.btc4h mulai Jan 2026, terlalu pendek untuk blok v4)."""
    h4 = resample(cached("BTCUSDT", "1H", REG_START, REG_END), 4 * H).reset_index(drop=True)
    h4["e200"] = ema(h4.c.to_numpy(), 200); return h4

def rwa_set():
    p = os.path.join(DATA, "rwa.json")
    if not os.path.exists(p):
        d = _get("contracts", {"productType": PT})
        json.dump(sorted(x["symbol"] for x in d if x.get("isRwa") == "YES"), open(p, "w"))
    return set(json.load(open(p)))

def exit_v(d, i, side, trail_at, n):
    """Sama dengan diag_core.swing_exit, ditambah parameter SL+ (trail_at R) & lebar pivot (n), dan waktu exit."""
    t, o, h, l, c, e200 = d["t"], d["o"], d["h"], d["l"], d["c"], d["e200"]
    entry = c[i]
    if side > 0: sl = min(l[i - 11:i + 1].min(), e200[i]) * 0.998; dist = (entry - sl) / entry
    else: sl = max(h[i - 11:i + 1].max(), e200[i]) * 1.002; dist = (sl - entry) / entry
    if not (0.003 <= dist <= 0.08): return None
    N = 1 / (dist + 0.0012); ee = entry * (1 + side * SLIP); trail = False; mfe = 0.0
    for j in range(i + 1, len(t)):
        if t[j] >= t[i] + 72 * H: xp, why, xt = c[j - 1], "hold72", t[j]; break
        if (side > 0 and l[j] <= sl) or (side < 0 and h[j] >= sl):
            xp = min(sl, o[j]) if side > 0 else max(sl, o[j]); why = "sl+" if trail else "sl"; xt = t[j] + M5; break
        fav = h[j] / ee - 1 if side > 0 else 1 - l[j] / ee; mfe = max(mfe, N * fav)
        if N * fav - N * FEE * 2 >= trail_at: trail = True
        if trail and j - n > i:
            k = j - n
            if side > 0 and l[k] == l[k - n:k + n + 1].min(): sl = max(sl, entry * 1.0022, l[k] * 0.998)
            if side < 0 and h[k] == h[k - n:k + n + 1].max(): sl = min(sl, entry * 0.9978, h[k] * 1.002)
    else: xp, why, xt = c[-1], "data_habis", t[-1] + M5
    xe = xp * (1 - side * SLIP); ret = (xe / ee - 1) * side
    return {"entry_t": int(t[i] + M5), "exit_t": int(xt), "dist": dist, "why": why, "R": N * ret - N * FEE * 2, "mfe": mfe}

def trades(tag, variants=VARIANTS):
    """Short T1 S0 di satu periode, semua varian exit. Entry sama untuk semua varian (exit tidak memengaruhi entry)."""
    cd = json.load(open(os.path.join(DATA, f"v1_cands_{tag}.json"))); rwa = rwa_set()
    jobs = [("short", c) for c in cd["short"]] + [("ctrl_short", c) for c in cd["ctrl"]]
    jobs = [j for j in jobs if j[1]["sym"] not in rwa]
    def one(job):
        grp, c = job
        try: d = prep(c["sym"], c["T"])
        except Exception: return []
        if d is None: return []
        d["atr"] = atr(d["h"], d["l"], d["c"]); out = []
        for i in entries(d, c["T"], -1, 1, 0):        # T1, S0, t0h=1
            first = exit_v(d, i, -1, *VARIANTS["X1"])
            if not first: continue                     # jarak SL di luar 0.3-8%: cari pemicu berikutnya (sama dgn v3)
            for name, (ta, n) in variants.items():
                r = first if name == "X1" else exit_v(d, i, -1, ta, n)
                out.append({"per": tag, "grp": grp, "sym": c["sym"], "T": c["T"], "var": name, **r})
            break
        return out
    with ThreadPoolExecutor(8) as ex: rows = sum(ex.map(one, jobs), [])
    df = pd.DataFrame(rows)
    h4 = btc4h_long(); assert df.entry_t.min() - 4 * H > h4.t.iat[200], "data BTC 4H terlalu pendek"
    df["btc"] = regime_at(df.entry_t.to_numpy(), h4)
    return df[df.btc < 0]                              # gerbang: short hanya saat BTC bear

def cap_filter(df, cap):
    """Ambil trade urut waktu entry; lewati bila posisi terbuka sudah = cap."""
    df = df.sort_values(["entry_t", "sym"]); keep, open_exits = [], []
    for idx, r in zip(df.index, df.itertuples()):
        open_exits = [x for x in open_exits if x > r.entry_t]
        if cap is None or len(open_exits) < cap: keep.append(idx); open_exits.append(r.exit_t)
    return df.loc[keep]

def avg_win(r):
    w = np.asarray(r)[np.asarray(r) > 0]; return round(float(w.mean()), 2) if len(w) else 0.0

def summary(g):
    s = stats(g.sort_values("entry_t").R); s["avg_win"] = avg_win(g.R); s["R_per_hari"] = round(g.R.sum() / DAYS, 2); return s

def part_a(df):
    rows = []
    for per, g in df[(df.grp == "short") & (df["var"] == "X1")].groupby("per"):
        for cap in CAPS:
            rows.append({"periode": per, "batas": cap or "tanpa", **summary(cap_filter(g, cap))})
    return pd.DataFrame(rows)

def pick(df):
    rows = []
    for name, g in df[df.grp == "short"].groupby("var"):
        rows.append({"var": name, **summary(g)})
    t = pd.DataFrame(rows).set_index("var")
    ok = t.loc[[v for v in ["X2", "X3", "X4", "X5"] if v in t.index]]
    ok = ok[ok.avg_win >= 2.0]
    return t, (ok.exp.idxmax() if len(ok) else None)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "insample":
        p = os.path.join(DATA, "v4_insample.pkl")
        if not os.path.exists(p): pd.concat([trades(t) for t in INSAMPLE]).to_pickle(p)
        df = pd.read_pickle(p)
        a = part_a(df); print("=== A: batas posisi (X1)\n" + a.to_string(index=False))
        t, choice = pick(df); print("\n=== B in-sample (4 periode)\n" + t.to_string()); print("PILIHAN:", choice)
        json.dump({"A": a.to_dict("records"), "B_insample": t.reset_index().to_dict("records"), "pilihan": choice},
                  open(os.path.join(DATA, "v4_insample.json"), "w"), indent=1, default=str)
    elif cmd == "test":
        out = os.path.join(DATA, "v4_test.json")
        if os.path.exists(out): sys.exit("v4_test.json sudah ada: uji hanya boleh dijalankan SEKALI.")
        choice = json.load(open(os.path.join(DATA, "v4_insample.json")))["pilihan"]
        if choice is None: sys.exit("Tidak ada varian dengan rata-rata menang >= 2.0R in-sample: bagian B GAGAL tanpa uji.")
        df = trades("v4", {k: VARIANTS[k] for k in {"X1", choice}})
        s = summary(df[(df.grp == "short") & (df["var"] == choice)]); base = summary(df[(df.grp == "short") & (df["var"] == "X1")])
        ctrl = summary(df[(df.grp == "ctrl_short") & (df["var"] == choice)])
        ck = checks(s, ctrl); ck["exp>=X1"] = s.get("exp", -9) >= base.get("exp", 9); ck["avg_win>=2R"] = s.get("avg_win", 0) >= 2.0
        other = all(v for k, v in ck.items() if k != "n>=60")
        v = "LOLOS" if all(ck.values()) else ("INDIKATIF" if other and s["n"] >= 30 else ("BELUM CUKUP DATA" if s["n"] < 30 else "GAGAL"))
        cap2 = summary(cap_filter(df[(df.grp == "short") & (df["var"] == choice)], 2))
        res = {"pilihan": choice, "vonis": v, "strategi": s, "X1": base, "kontrol": ctrl, "cek": ck, "batas2": cap2}
        print(json.dumps(res, indent=1, default=str)); json.dump(res, open(out, "w"), indent=1, default=str)

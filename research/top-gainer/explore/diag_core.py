"""Bedah komponen: bagian mana yang membuat core merugi? (in-sample, 3 periode Apr-Des 2026, data cache yang ada)
Komponen diuji satu per satu dengan parameter squeeze TETAP (tidak dioptimasi):
  pemicu  T0 = close tembus BB atas (v1/v2)      T1 = candle hijau pendek-sedang + volume besar saat squeeze (koreksi Nanda E1)
  setup   S0 = EMA21 di sisi tren saja            S1 = cross EMA SEKALI setelah tren panjang (koreksi G5, penanda mulai pantau)
  exit    X0 = v1 (trail low 12 bar + exit cross 15m)   X1 = tanpa cross; SL+ ke swing low 5m terkonfirmasi (koreksi G5/G3)
Short hanya saat BTC bear (koreksi A3)."""
import os, sys, json, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import DATA
from v1 import prep, exit_sim, FEE, SLIP, H, M5
from v1_report import stats
from ind import atr
from regime import regime_at, btc4h

G, P, V = 0.015, 40, 2.0
LONGTREND, FRESH = 120, 288   # tren sebelum cross >= 10 jam (5m); cross <= 24 jam sebelum entry, tanpa cross ulang

def entries(d, T, side, trig, setup, t0h=1):
    """t0h=1: entry hanya setelah bar kandidat (23:00 UTC) SELESAI. Versi lama (t0h=0, dipakai v0-v3 & diag_core.pkl)
    membolehkan entry di dalam jam kandidat = lookahead (syarat gerak >=2% baru pasti saat bar tutup). Lihat RESULTS_v3.md."""
    t, o, h, l, c, e21, e200 = d["t"], d["o"], d["h"], d["l"], d["c"], d["e21"], d["e200"]
    close_t = t + M5; win = (close_t > T + t0h * H) & (close_t <= T + 17 * H)
    bbr_prev = np.r_[np.nan, d["bbr"][:-1]]
    a = d["atr"]; body = np.abs(c - o)
    if side > 0:
        reg, gap = e21 > e200, (e21 - e200) / c
        touch = pd.Series(l - e21).rolling(6).min().shift(1).to_numpy() <= 0
        colour = c > o; above = c > e21
    else:
        reg, gap = e21 < e200, (e200 - e21) / c
        touch = pd.Series(h - e21).rolling(6).max().shift(1).to_numpy() >= 0
        colour = c < o; above = c < e21
    sq = win & reg & (gap <= G) & (bbr_prev <= P) & touch
    if trig == 0: ok = sq & colour & ((c > d["bbu"]) if side > 0 else (c < d["bbl"])) & (d["vr"] >= V)
    else: ok = sq & colour & above & (body >= 0.2 * a) & (body <= 1.0 * a) & (d["vr"] >= V)
    if setup == 1:
        sgn = np.sign(e21 - e200); age = d["age"]; ok &= (age <= FRESH)
        # panjang tren SEBELUM cross terakhir (sisi berlawanan)
        prev = np.zeros(len(c), int)
        for i in np.flatnonzero(ok):
            k = i - age[i] - 1          # bar terakhir sebelum cross
            if k < 0 or sgn[k] != -side: ok[i] = False; continue
            prev[i] = d["age"][k] + 1
            if prev[i] < LONGTREND: ok[i] = False
    ok[:250] = False
    return np.flatnonzero(ok)

def swing_exit(d, i, side, n=3):
    t, o, h, l, c, e200 = d["t"], d["o"], d["h"], d["l"], d["c"], d["e200"]
    entry = c[i]
    if side > 0: sl = min(l[i - 11:i + 1].min(), e200[i]) * 0.998; dist = (entry - sl) / entry
    else: sl = max(h[i - 11:i + 1].max(), e200[i]) * 1.002; dist = (sl - entry) / entry
    if not (0.003 <= dist <= 0.08): return None
    N = 1 / (dist + 0.0012); ee = entry * (1 + side * SLIP); trail = False; mfe = 0.0
    for j in range(i + 1, len(t)):
        if t[j] >= t[i] + 72 * H: xp, why = c[j - 1], "hold72"; break
        if (side > 0 and l[j] <= sl) or (side < 0 and h[j] >= sl):
            xp = min(sl, o[j]) if side > 0 else max(sl, o[j]); why = "sl+" if trail else "sl"; break
        fav = h[j] / ee - 1 if side > 0 else 1 - l[j] / ee; mfe = max(mfe, N * fav)
        if N * fav - N * FEE * 2 >= 1.5: trail = True
        if trail and j - n > i:
            k = j - n  # pivot terkonfirmasi n bar kemudian
            if side > 0 and l[k] == l[k - n:k + n + 1].min(): sl = max(sl, entry * 1.0022, l[k] * 0.998)
            if side < 0 and h[k] == h[k - n:k + n + 1].max(): sl = min(sl, entry * 0.9978, h[k] * 1.002)
    else: xp, why = c[-1], "data_habis"
    xe = xp * (1 - side * SLIP); ret = (xe / ee - 1) * side
    return {"entry_t": int(t[i] + M5), "dist": dist, "why": why, "R": N * ret - N * FEE * 2, "mfe": mfe}

def mfe_of(d, i, side, r):
    """MFE (R) untuk exit v1, dihitung terpisah agar bisa dibanding."""
    t, h, l, c = d["t"], d["h"], d["l"], d["c"]; ee = c[i] * (1 + side * SLIP); N = 1 / (r["dist"] + 0.0012)
    j1 = np.searchsorted(t, t[i] + 72 * H)
    fav = (h[i + 1:j1] / ee - 1) if side > 0 else (1 - l[i + 1:j1] / ee)
    return float(N * fav.max()) if len(fav) else 0.0

VARIANTS = [(tr, se, ex) for tr in (0, 1) for se in (0, 1) for ex in (0, 1)]

def run(tag):
    cd = json.load(open(os.path.join(DATA, f"v1_cands_{tag}.json")))
    jobs = [("long", 1, c) for c in cd["long"]] + [("short", -1, c) for c in cd["short"]] + \
           [("ctrl_long", 1, c) for c in cd["ctrl"]] + [("ctrl_short", -1, c) for c in cd["ctrl"]]
    def one(job):
        grp, side, c = job
        try: d = prep(c["sym"], c["T"])
        except Exception: return []
        if d is None: return []
        d["atr"] = atr(d["h"], d["l"], d["c"]); out = []
        for tr, se, ex in VARIANTS:
            for i in entries(d, c["T"], side, tr, se):
                r = exit_sim(d, i, side) if ex == 0 else swing_exit(d, i, side)
                if r:
                    if ex == 0: r = {**r, "mfe": mfe_of(d, i, side, r)}
                    out.append({"per": tag, "grp": grp, "sym": c["sym"], "T": c["T"], "trig": tr, "setup": se, "exit": ex, **{k: r[k] for k in ("entry_t", "dist", "why", "R", "mfe")}})
                    break
        return out
    rows = []
    with ThreadPoolExecutor(8) as ex:
        for k, r in enumerate(ex.map(one, jobs)):
            rows += r
            if k % 2000 == 0: print(tag, k, "/", len(jobs), flush=True)
    return rows

if __name__ == "__main__":
    p = os.path.join(DATA, "diag_core.pkl")
    if not os.path.exists(p):
        df = pd.DataFrame(sum((run(t) for t in ["oos", "fresh", "disc"]), [])); df.to_pickle(p)
    df = pd.read_pickle(p)
    df["side"] = np.where(df.grp.str.endswith("long"), 1, -1); df["btc"] = regime_at(df.entry_t.to_numpy(), btc4h())
    df = df[(df.side > 0) | (df.btc < 0)]  # short hanya saat BTC bear
    rows = []
    for (grp, tr, se, ex), g in df.groupby(["grp", "trig", "setup", "exit"]):
        s = stats(g.sort_values("entry_t").R)
        rows.append({"grp": grp, "pemicu": "T1 candle akumulasi" if tr else "T0 tembus BB", "setup": "S1 cross sekali" if se else "S0",
                     "exit": "X1 swing, tanpa cross" if ex else "X0 v1", **{k: s.get(k) for k in ("n", "win", "exp", "PF", "maxDD")},
                     **{f"exp_{q}": round(g[g.per == q].R.mean(), 3) for q in ("oos", "fresh", "disc")},
                     "mfe_med": round(g.mfe.median(), 2), "mfe>=2R%": round(100 * (g.mfe >= 2).mean(), 1), "mfe>=5R%": round(100 * (g.mfe >= 5).mean(), 1)})
    t = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    for grp in ["long", "ctrl_long", "short", "ctrl_short"]:
        print(f"\n=== {grp}"); print(t[t.grp == grp].drop(columns="grp").to_string(index=False))

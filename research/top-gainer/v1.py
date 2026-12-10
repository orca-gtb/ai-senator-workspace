"""Squeeze Combo v1 (lihat PREREG_v1.md).
python3 v1.py fetch disc|fresh   -> bangun kandidat + unduh 5m/15m
python3 v1.py sim disc|fresh [combo_json]  -> simulasi grid (atau satu kombinasi)
"""
import itertools, json, os, random, sys, pickle
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from bitget import cached, DATA
from ind import ema, rsi, resample
H, D, M5, M15 = 3_600_000, 86_400_000, 300_000, 900_000
FEE, SLIP = 0.0006, 0.0005
DAYS = 75

def meta(tag):
    return json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))

def build(tag):
    m = meta(tag); END, START = m["end"], m["start"]
    Ts = [END - (DAYS - k) * D - H for k in range(DAYS)]
    longs, shorts, pool = [], [], {}
    for s in m["symbols"]:
        sym = s["symbol"]; p = os.path.join(DATA, f"{sym}_1H_{START}_{END}.pkl")
        if not os.path.exists(p): continue
        h1 = pd.read_pickle(p)
        if len(h1) < 900: continue
        h4 = resample(h1, 4 * H); r4 = rsi(h4.c.to_numpy()); first = h1.t.iat[0]
        idx = dict(zip(h1.t, range(len(h1))))
        for di, T in enumerate(Ts):
            if first > T - 35 * D or T not in idx: continue
            b = h1.iloc[idx[T]]
            if b.o <= 0: continue
            k = h4.t.searchsorted(T, side="right") - 2; r = r4[k] if k >= 0 else 50
            info = {"sym": sym, "T": int(T), "day": di, "rsi4h": float(r)}
            up, dn = (b.h - b.o) / b.o >= 0.02, (b.o - b.l) / b.o >= 0.02
            if up and r < 80: longs.append(info)
            if dn and r > 20: shorts.append(info)
            if not up and not dn: pool.setdefault(T, []).append(info)
    rnd = random.Random(7); ctrl = []
    per = {}
    for c in longs: per[c["T"]] = per.get(c["T"], 0) + 1
    for T, n in per.items(): ctrl += rnd.sample(pool.get(T, []), min(n, len(pool.get(T, []))))
    return longs, shorts, ctrl

def fetch(tag):
    L, S, C = build(tag)
    print(tag, "long", len(L), "short", len(S), "kontrol", len(C), flush=True)
    json.dump({"long": L, "short": S, "ctrl": C}, open(os.path.join(DATA, f"v1_cands_{tag}.json"), "w"))
    uniq = {(c["sym"], c["T"]) for c in L + S + C}
    done = [0]
    def job(k):
        sym, T = k
        try:
            cached(sym, "5m", T - 34 * H, T + 90 * H); cached(sym, "15m", T - 52 * H, T + 90 * H)
        except Exception as e: print("ERR", sym, T, str(e)[:60], flush=True)
        done[0] += 1
        if done[0] % 200 == 0: print("progress", done[0], "/", len(uniq), flush=True)
    with ThreadPoolExecutor(16) as ex: list(ex.map(job, sorted(uniq)))
    print("SELESAI", flush=True)

def prep(sym, T):
    m5 = cached(sym, "5m", T - 34 * H, T + 90 * H).reset_index(drop=True)
    m15 = cached(sym, "15m", T - 52 * H, T + 90 * H).reset_index(drop=True)
    if len(m5) < 500 or len(m15) < 300: return None
    t, o, h, l, c, q = (m5[k].to_numpy(dtype=float) for k in "tohlcq")
    e21, e200 = ema(c, 21), ema(c, 200)
    cs = pd.Series(c); mid = cs.rolling(21).mean(); sd = cs.rolling(21).std(ddof=0)
    bbu, bbl = (mid + 1.5 * sd).to_numpy(), (mid - 1.5 * sd).to_numpy()
    bbw = pd.Series((3 * sd / mid).to_numpy())
    bbr = bbw.rolling(144).rank(pct=True).to_numpy() * 100
    vr = (pd.Series(q) / pd.Series(q).rolling(20).mean().shift(1)).to_numpy()
    sgn = np.sign(e21 - e200); age = np.zeros(len(c), int)
    for i in range(1, len(c)): age[i] = age[i - 1] + 1 if sgn[i] == sgn[i - 1] else 0
    t15, c15 = m15.t.to_numpy(), m15.c.to_numpy(dtype=float)
    f21, f200 = ema(c15, 21), ema(c15, 200); r15 = rsi(c15)
    h1 = resample(m15, H); r1h = rsi(h1.c.to_numpy()); t1h = h1.t.to_numpy()
    # RSI bar 15m / 1H yang sudah selesai saat close bar 5m i
    k15 = np.searchsorted(t15, t + M5 - M15, side="right") - 1
    k1h = np.searchsorted(t1h, t + M5 - H, side="right") - 1
    rs15 = np.where(k15 >= 0, r15[np.clip(k15, 0, None)], 50); rs1h = np.where(k1h >= 0, r1h[np.clip(k1h, 0, None)], 50)
    return dict(t=t, o=o, h=h, l=l, c=c, e21=e21, e200=e200, bbu=bbu, bbl=bbl, bbr=bbr, vr=vr, age=age,
                rs15=rs15, rs1h=rs1h, t15=t15, f21=f21, f200=f200)

def entries(d, T, side, G, P, V, A, R):
    t, o, h, l, c, e21, e200 = d["t"], d["o"], d["h"], d["l"], d["c"], d["e21"], d["e200"]
    n = len(c); close_t = t + M5
    win = (close_t > T) & (close_t <= T + 17 * H)
    bbr_prev = np.r_[np.nan, d["bbr"][:-1]]
    if side > 0:
        reg = e21 > e200; gap = (e21 - e200) / c
        touch = pd.Series(l - e21).rolling(6).min().shift(1).to_numpy() <= 0
        trig = (c > d["bbu"]) & (c > o)
        rsok = (d["rs15"] >= 50) & (d["rs15"] <= 70) & (d["rs1h"] >= 50) & (d["rs1h"] <= 70)
    else:
        reg = e21 < e200; gap = (e200 - e21) / c
        touch = pd.Series(h - e21).rolling(6).max().shift(1).to_numpy() >= 0
        trig = (c < d["bbl"]) & (c < o)
        rsok = (d["rs15"] >= 30) & (d["rs15"] <= 50) & (d["rs1h"] >= 30) & (d["rs1h"] <= 50)
    ok = win & reg & (gap <= G) & (bbr_prev <= P) & touch & trig & (d["vr"] >= V)
    ok[:250] = False
    if A: ok &= d["age"] <= 72
    if R: ok &= rsok
    return np.flatnonzero(ok)

def exit_sim(d, i, side):
    t, o, h, l, c, e200 = d["t"], d["o"], d["h"], d["l"], d["c"], d["e200"]
    entry = c[i]
    if side > 0: sl = min(l[i - 11:i + 1].min(), e200[i]) * 0.998; dist = (entry - sl) / entry
    else: sl = max(h[i - 11:i + 1].max(), e200[i]) * 1.002; dist = (sl - entry) / entry
    if not (0.003 <= dist <= 0.08): return None
    N = 1 / (dist + 0.0012); ee = entry * (1 + side * SLIP)
    t15, f21, f200 = d["t15"], d["f21"], d["f200"]
    trail = False; xp = None; why = "hold72"
    for j in range(i + 1, len(t)):
        if t[j] >= t[i] + 72 * H: xp = c[j - 1]; break
        if (side > 0 and l[j] <= sl) or (side < 0 and h[j] >= sl):
            xp = min(sl, o[j]) if side > 0 else max(sl, o[j]); why = "sl+" if trail else "sl"; break
        fav = h[j] / ee - 1 if side > 0 else 1 - l[j] / ee
        if N * fav - N * FEE * 2 >= 1.5: trail = True
        if trail:
            if side > 0: sl = max(sl, entry * 1.0022, l[max(0, j - 11):j + 1].min())
            else: sl = min(sl, entry * 0.9978, h[max(0, j - 11):j + 1].max())
        k = np.searchsorted(t15, t[j] + M5 - M15, side="right") - 1
        if k > 200 and t15[k] > t[i] and t15[k] + M15 <= t[j] + M5:
            if (side > 0 and f21[k] < f200[k] and f21[k - 1] >= f200[k - 1]) or (side < 0 and f21[k] > f200[k] and f21[k - 1] <= f200[k - 1]):
                xp = c[j]; why = "lelah"; break
    else: xp = c[-1]; why = "data_habis"
    xe = xp * (1 - side * SLIP); ret = (xe / ee - 1) * side
    return {"entry_t": int(t[i] + M5), "entry": entry, "dist": dist, "why": why, "R": N * ret - N * FEE * 2}

GRID = list(itertools.product([0.005, 0.01, 0.015], [20, 40], [1.5, 2.5], [0, 1], [0, 1]))

def sim(tag, combos=None):
    cd = json.load(open(os.path.join(DATA, f"v1_cands_{tag}.json")))
    combos = combos or GRID
    jobs = [("long", 1, c) for c in cd["long"]] + [("short", -1, c) for c in cd["short"]] + \
           [("ctrl_long", 1, c) for c in cd["ctrl"]] + [("ctrl_short", -1, c) for c in cd["ctrl"]]
    def one(job):
        grp, side, c = job
        try: d = prep(c["sym"], c["T"])
        except Exception: return []
        if d is None: return []
        out, memo = [], {}
        for G, P, V, A, R in combos:
            for i in entries(d, c["T"], side, G, P, V, A, R):
                if i not in memo: memo[i] = exit_sim(d, i, side)
                if memo[i]: out.append({"grp": grp, "sym": c["sym"], "T": c["T"], "day": c["day"], "G": G, "P": P, "V": V, "A": A, "RS": R, **memo[i]}); break
        return out
    rows = []
    with ThreadPoolExecutor(8) as ex:
        for k, r in enumerate(ex.map(one, jobs)):
            rows += r
            if k % 500 == 0: print("sim", k, "/", len(jobs), flush=True)
    df = pd.DataFrame(rows); df.to_csv(os.path.join(DATA, f"v1_trades_{tag}.csv"), index=False)
    print("SELESAI", len(df), flush=True)

if __name__ == "__main__":
    cmd, tag = sys.argv[1], sys.argv[2]
    if cmd == "fetch": fetch(tag)
    else: sim(tag, [tuple(x) for x in json.loads(sys.argv[3])] if len(sys.argv) > 3 else None)

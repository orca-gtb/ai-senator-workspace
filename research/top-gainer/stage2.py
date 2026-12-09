"""Tahap 2: kandidat as-of 06:00-06:50 WIB, pemicu 1m, simulasi + kontrol acak."""
import json, os, random, sys
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
from bitget import cached, DATA
from ind import rsi, resample
from sim import trigger_1m, simulate
H, D = 3_600_000, 86_400_000
meta = json.load(open(os.path.join(DATA, "meta.json"))); END = meta["end"]
DAYS = 75; SPLIT = 50
Ts = [END - (DAYS - k) * D - H for k in range(DAYS)]  # 23:00 UTC = 06:00 WIB besoknya
cands, pool = [], {}
for s in meta["symbols"]:
    sym = s["symbol"]
    p = [f for f in os.listdir(DATA) if f.startswith(sym + "_1H_")]
    if not p: continue
    h1 = pd.read_pickle(os.path.join(DATA, p[0]))
    if len(h1) < 900: continue
    h4 = resample(h1, 4 * H); r4 = rsi(h4.c.to_numpy()); first = h1.t.iat[0]
    idx = dict(zip(h1.t, range(len(h1))))
    for di, T in enumerate(Ts):
        if first > T - 35 * D or T not in idx: continue
        b = h1.iloc[idx[T]]
        k = h4.t.searchsorted(T, side="right") - 2  # 4H selesai terakhir sebelum T
        r = r4[k] if k >= 0 else 100
        info = {"sym": sym, "T": T, "day": di, "rsi4h": r, "q24": h1.q.iloc[max(0, idx[T] - 24):idx[T]].sum(), "up1h": (b.h - b.o) / b.o}
        if b.o > 0 and (b.h - b.o) / b.o >= 0.02: cands.append(info)
        else: pool.setdefault(T, []).append(info)
rnd = random.Random(42); ctrl = []
by_day = {}
for c in cands: by_day[c["T"]] = by_day.get(c["T"], 0) + 1
for T, n in by_day.items(): ctrl += rnd.sample(pool.get(T, []), min(n, len(pool.get(T, []))))
print("prefilter", len(cands), "kontrol", len(ctrl), flush=True)

def run(info, is_ctrl):
    T = info["T"]
    try:
        if is_ctrl: trig = T + 50 * 60_000
        else:
            if info["rsi4h"] >= 80: return {**info, "ctrl": 0, "status": "rsi4h>=80"}
            trig = trigger_1m(cached(info["sym"], "1m", T, T + H), T)
            if trig is None: return {**info, "ctrl": 0, "status": "no_trigger"}
        m5 = cached(info["sym"], "5m", T - 17 * H, T + 90 * H)
        m15 = cached(info["sym"], "15m", T - 52 * H, T + 90 * H)
        tr = simulate(m5, m15, trig, T + 17 * H)
        return {**info, "ctrl": int(is_ctrl), "trig": trig, "status": "trade" if tr else "no_entry", **(tr or {})}
    except Exception as e:
        return {**info, "ctrl": int(is_ctrl), "status": "err:" + str(e)[:60]}

jobs = [(c, False) for c in cands] + [(c, True) for c in ctrl]
out = []
with ThreadPoolExecutor(16) as ex:
    for i, r in enumerate(ex.map(lambda a: run(*a), jobs)):
        out.append(r)
        if i % 100 == 0: print("progress", i, "/", len(jobs), flush=True)
pd.DataFrame(out).to_csv(os.path.join(DATA, "results.csv"), index=False)
print("SELESAI", flush=True)

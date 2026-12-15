"""Sebastian Lab Batch 1 — pengunduh data (publik Bitget, tanpa API key). Lihat PREREG_batch1.md.

  python3 lab_data.py h1        # 1H semua simbol crypto non-RWA, 1 Nov 2024 .. 13 Des 2026 (kandidat, umur, RSI, rezim, breadth)
  python3 lab_data.py m5 disc   # 5m kontinu 8 Sep .. 29 Nov 2025 (Discovery; lanjutannya dari data/m5c blok v4)
  python3 lab_data.py m5 bersih # 5m kontinu 25 Jan .. 8 Sep 2025 (Holdout-Bersih)
  python3 lab_data.py m1        # 1m bar 06:00 WIB (23:00-00:00 UTC) untuk kandidat K0 (syarat K1)
Semua resumable: berkas yang sudah ada dilewati.
"""
import os, sys, json, time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
from bitget import DATA, candles, symbols

H, D = 3_600_000, 86_400_000
LAB = os.path.join(DATA, "lab"); os.makedirs(LAB, exist_ok=True)
for sub in ("h1", "m5", "m1"): os.makedirs(os.path.join(LAB, sub), exist_ok=True)
H1_START, H1_END = 1730419200000, 1797120000000      # 2024-11-01 .. 2026-12-13 UTC
SEG = {"disc": (1757289600000, 1764374400000),        # 2025-09-08 .. 2025-11-29 UTC (m5c blok v4 mulai 2025-11-27 13:00)
       "bersih": (1737763200000, 1757289600000)}      # 2025-01-25 .. 2025-09-08 UTC

def universe():
    p = os.path.join(LAB, "universe.json")
    if not os.path.exists(p):
        rwa = set(json.load(open(os.path.join(DATA, "rwa.json"))))
        u = [s for s in symbols() if s["symbol"] not in rwa and s["symbol"].endswith("USDT")]
        json.dump(u, open(p, "w"))
    return json.load(open(p))

def run(jobs, fn, label):
    done = [0]
    def job(x):
        try: fn(x)
        except Exception as e: print("ERR", label, x, str(e)[:80], flush=True)
        done[0] += 1
        if done[0] % 50 == 0: print(label, "progress", done[0], "/", len(jobs), flush=True)
    with ThreadPoolExecutor(12) as ex: list(ex.map(job, jobs))
    print("SELESAI", label, len(jobs), flush=True)

def h1():
    syms = [s["symbol"] for s in universe()]
    def fn(sym):
        p = os.path.join(LAB, "h1", f"{sym}.pkl")
        if not os.path.exists(p): candles(sym, "1H", H1_START, H1_END).to_pickle(p)
    run(syms, fn, "h1")

def m5(seg):
    M5_START, M5_END = SEG[seg]; syms = []
    for s in universe():
        p = os.path.join(LAB, "h1", f"{s['symbol']}.pkl")
        if os.path.exists(p):
            d = pd.read_pickle(p)
            if len(d) and d.t.iat[0] < M5_END - 2 * D: syms.append(s["symbol"])   # punya data sebelum akhir segmen
    def fn(sym):
        p = os.path.join(LAB, "m5", f"{sym}_{seg}.pkl")
        if not os.path.exists(p): candles(sym, "5m", M5_START, M5_END).to_pickle(p)
    run(syms, fn, "m5_" + seg)

def m1():
    cands = json.load(open(os.path.join(LAB, "k0_days.json")))     # [[sym, T0], ...] dibuat lab_engine.py k0
    def fn(x):
        sym, T0 = x; p = os.path.join(LAB, "m1", f"{sym}_{T0}.pkl")
        if not os.path.exists(p): candles(sym, "1m", T0 - H, T0).to_pickle(p)
    run([tuple(x) for x in cands], fn, "m1")

if __name__ == "__main__":
    {"h1": h1, "m5": m5, "m1": m1}[sys.argv[1]](*sys.argv[2:])

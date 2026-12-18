"""Penyimpanan 5m KONTINU per simbol crypto per periode (dipakai bersama v6, kandidat B2, v5).

Rentang: [awal jendela 75 hari - 34 jam, akhir periode + 90 jam) = cukup untuk tiap kandidat [a-34j, a+90j).
  python3 m5store.py fetch <tag>     # resumable: simbol yang sudah tersimpan dilewati
"""
import os, sys, json, time, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from bitget import DATA, candles

H, D = 3_600_000, 86_400_000
DIR = os.path.join(DATA, "m5c"); os.makedirs(DIR, exist_ok=True)

def meta(tag):
    return json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))

def span(tag):
    m = meta(tag); return m["end"] - 75 * D - H - 34 * H, min(m["end"] + 90 * H, int(time.time() * 1000) // 300_000 * 300_000)

def universe(tag):
    """Simbol crypto (bukan RWA) dengan data 1H periode itu >= 900 bar (syarat yang sama dengan v1.build)."""
    m = meta(tag); rwa = set(json.load(open(os.path.join(DATA, "rwa.json"))))
    out = []
    for s in m["symbols"]:
        p = os.path.join(DATA, f"{s['symbol']}_1H_{m['start']}_{m['end']}.pkl")
        if s["symbol"] in rwa or not os.path.exists(p): continue
        if len(pd.read_pickle(p)) >= 900: out.append(s["symbol"])
    return out

def path(sym, tag): return os.path.join(DIR, f"{sym}_{tag}.pkl")

_cache = {}
def load(sym, tag):
    k = (sym, tag)
    if k not in _cache:
        p = path(sym, tag); _cache[k] = pd.read_pickle(p) if os.path.exists(p) else None
        if len(_cache) > 64: _cache.pop(next(iter(_cache)))
    return _cache[k]

def window(sym, tag, a):
    """Bar 5m [a-34j, a+90j) — sama persis dengan berkas per kandidat lama (cached(sym,'5m',T-34H,T+90H))."""
    m5 = load(sym, tag)
    if m5 is None: return None
    return m5[(m5.t >= a - 34 * H) & (m5.t < a + 90 * H)].reset_index(drop=True)

def fetch(tag):
    s0, s1 = span(tag); syms = universe(tag); done = [0]
    print(tag, "simbol", len(syms), "rentang jam", (s1 - s0) // H, flush=True)
    def job(sym):
        p = path(sym, tag)
        if not os.path.exists(p):
            try: candles(sym, "5m", s0, s1).to_pickle(p)
            except Exception as e: print("ERR", sym, str(e)[:80], flush=True)
        done[0] += 1
        if done[0] % 25 == 0: print("progress", done[0], "/", len(syms), flush=True)
    with ThreadPoolExecutor(12) as ex: list(ex.map(job, syms))
    print("SELESAI", tag, flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "fetch": fetch(sys.argv[2])

"""Pengambil data publik Bitget USDT-M (tanpa API key). Cache ke data/."""
import os, time, threading, json
import requests, pandas as pd

BASE = "https://api.bitget.com/api/v2/mix/market"
PT = "USDT-FUTURES"
GMS = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1H": 3_600_000, "4H": 14_400_000}
DATA = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA, exist_ok=True)
_lock = threading.Lock(); _last = [0.0]
S = requests.Session()

def _get(path, params, tries=6):
    for k in range(tries):
        with _lock:  # ~16 req/dtk global (batas publik 20/dtk)
            w = _last[0] + 0.06 - time.time()
            if w > 0: time.sleep(w)
            _last[0] = time.time()
        try:
            r = S.get(f"{BASE}/{path}", params=params, timeout=20)
            if r.status_code == 429: time.sleep(2 + k); continue
            j = r.json()
            if j.get("code") != "00000": raise RuntimeError(j.get("msg"))
            return j["data"]
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(1 + k)

def symbols():
    d = _get("contracts", {"productType": PT})
    return [{"symbol": x["symbol"], "launch": int(x.get("launchTime") or 0), "status": x.get("symbolStatus")} for x in d]

def candles(sym, gran, start_ms, end_ms):
    """Bar [start,end) urut naik. Kolom: t,o,h,l,c,v(base),q(quote)."""
    step = GMS[gran]; out = {}; end = end_ms
    while end > start_ms:
        d = _get("history-candles", {"symbol": sym, "productType": PT, "granularity": gran, "endTime": end, "limit": 200})
        if not d: break
        for r in d: out[int(r[0])] = [float(x) for x in r[1:7]]
        first = min(int(r[0]) for r in d)
        if first >= end: break
        end = first
        if len(d) < 200 and first > start_ms: break  # belum listing
    rows = [[t] + v for t, v in sorted(out.items()) if start_ms <= t < end_ms]
    return pd.DataFrame(rows, columns=["t", "o", "h", "l", "c", "v", "q"])

def cached(sym, gran, start_ms, end_ms):
    p = os.path.join(DATA, f"{sym}_{gran}_{start_ms}_{end_ms}.pkl")
    if os.path.exists(p): return pd.read_pickle(p)
    df = candles(sym, gran, start_ms, end_ms); df.to_pickle(p); return df

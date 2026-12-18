"""Rezim pasar: BTC 4H close vs EMA200 4H (bar 4H terakhir yang SUDAH selesai saat entry)."""
import os, numpy as np, pandas as pd
from bitget import cached, DATA
from ind import ema, resample
H = 3_600_000
START, END = 1767225600000, 1796860800000  # 1 Jan 2026 .. 10 Des 2026 UTC

def btc4h():
    h1 = cached("BTCUSDT", "1H", START, END)
    h4 = resample(h1, 4 * H).reset_index(drop=True)
    h4["e21"], h4["e200"] = ema(h4.c.to_numpy(), 21), ema(h4.c.to_numpy(), 200)
    return h4

def regime_at(ts, h4=None):
    """+1 bull / -1 bear untuk tiap timestamp (ms) entry."""
    h4 = btc4h() if h4 is None else h4
    t = h4.t.to_numpy(); ts = np.asarray(ts)
    k = np.searchsorted(t, ts - 4 * H, side="right") - 1  # bar 4H yang close <= ts
    c, e = h4.c.to_numpy()[k], h4.e200.to_numpy()[k]
    return np.where(c > e, 1, -1)

if __name__ == "__main__":
    h4 = btc4h(); h4["dt"] = pd.to_datetime(h4.t, unit="ms")
    h4["reg"] = np.where(h4.c > h4.e200, 1, -1)
    h4["bulan"] = h4.dt.dt.strftime("%Y-%m")
    print(h4[h4.dt >= "2026-03-01"].groupby("bulan").agg(c0=("c", "first"), c1=("c", "last"), bull_pct=("reg", lambda x: round(100 * (x > 0).mean()))).to_string())

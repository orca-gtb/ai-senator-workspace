"""Taker buy/sell per bar dari transaksi publik Bitget (`fills-history`), untuk riset aliran uang (B7).

Kenapa skrip ini, bukan perekam live: endpoint `taker-buy-sell` Bitget hanya punya data untuk 18 dari 464 pair
crypto (13 Des 2026), dan hanya 30 bar. `fills-history` punya SEMUA pair, sisi taker (Buy/Sell) per transaksi,
dan bisa ditarik mundur sampai 90 hari. Batas 90 hari = riset taker flow harus dikerjakan < 90 hari setelah
kejadiannya. OI tidak punya riwayat sama sekali -> itu yang direkam live (orca-journal lib/flow/recorder.ts).

Pakai:
  python3 fills_flow.py FIGHTUSDT 2026-12-13T10:00 2026-12-13T11:00 [5m]
  from fills_flow import taker_bars; df = taker_bars("FIGHTUSDT", start_ms, end_ms, "5m")
"""
import sys
import time

import pandas as pd
import requests

URL = "https://api.bitget.com/api/v2/mix/market/fills-history"
MAX_AGE_MS = 90 * 86_400_000
_last = [0.0]


def _get(params, tries=4):
    for a in range(tries):
        wait = 0.06 - (time.time() - _last[0])  # ±16 req/dtk, di bawah batas publik ±20/dtk per IP
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        r = requests.get(URL, params=params, timeout=15)
        if r.status_code == 429:
            time.sleep(1 + a)
            continue
        j = r.json()
        if j.get("code") != "00000":
            raise RuntimeError(f"fills-history {params.get('symbol')}: {j.get('code')} {j.get('msg')}")
        return j.get("data") or []
    raise RuntimeError("fills-history: 429 berulang")


def fills(sym, start_ms, end_ms):
    """Semua transaksi di [start_ms, end_ms). Bitget mengembalikan maks 1000 terbaru per call -> mundur per halaman."""
    if start_ms < time.time() * 1000 - MAX_AGE_MS + 60_000:
        raise ValueError("fills-history hanya tersedia 90 hari ke belakang")
    out, end = {}, end_ms - 1
    while end >= start_ms:
        d = _get({"symbol": sym, "productType": "USDT-FUTURES", "limit": 1000, "startTime": start_ms, "endTime": end})
        if not d:
            break
        for x in d:
            out[x["tradeId"]] = x
        oldest = min(int(x["ts"]) for x in d)
        if len(d) < 1000:
            break
        # halaman penuh: lanjut dari transaksi tertua; transaksi di milidetik yang sama ditangkap ulang lalu didedupe
        end = oldest if oldest < end else oldest - 1
    df = pd.DataFrame(out.values())
    if not len(df):
        return pd.DataFrame(columns=["ts", "price", "size", "side"])
    df["ts"] = df.ts.astype("int64")
    df["price"] = df.price.astype(float)
    df["size"] = df["size"].astype(float)
    df = df[(df.ts >= start_ms) & (df.ts < end_ms)]
    return df.sort_values("ts").reset_index(drop=True)[["ts", "price", "size", "side"]]


def taker_bars(sym, start_ms, end_ms, bar="5m"):
    """Per bar: volume taker beli/jual (USDT), jumlah transaksi, rasio beli. Bar tanpa transaksi = 0."""
    ms = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1h": 3_600_000}[bar]
    f = fills(sym, start_ms, end_ms)
    idx = pd.Index(range(start_ms // ms * ms, end_ms, ms), name="t")
    if not len(f):
        return pd.DataFrame(0.0, index=idx, columns=["buy_usdt", "sell_usdt", "n"]).assign(buy_ratio=float("nan"))
    f["t"] = f.ts // ms * ms
    f["usdt"] = f.price * f["size"]
    f["buy"] = f.usdt.where(f.side.str.lower() == "buy", 0.0)
    f["sell"] = f.usdt.where(f.side.str.lower() == "sell", 0.0)
    g = f.groupby("t").agg(buy_usdt=("buy", "sum"), sell_usdt=("sell", "sum"), n=("usdt", "size"))
    g = g.reindex(idx, fill_value=0.0)
    tot = g.buy_usdt + g.sell_usdt
    g["buy_ratio"] = g.buy_usdt / tot.where(tot > 0)
    return g


if __name__ == "__main__":
    sym, a, b = sys.argv[1], sys.argv[2], sys.argv[3]
    bar = sys.argv[4] if len(sys.argv) > 4 else "5m"
    ms = lambda s: int(pd.Timestamp(s, tz="UTC").timestamp() * 1000)  # noqa: E731
    print(taker_bars(sym, ms(a), ms(b), bar).to_string())

"""Pembaca rekaman aliran uang Sebastian (Tahap 3, orca-journal lib/flow/recorder.ts).

Sumber: file .txt.gz dari arsip harian (repo SEBASTIAN_FLOW_REPO, path flow/YYYY/MM/YYYY-MM-DD.txt.gz)
atau unduhan per jam: GET /api/sebastian/flow?hour=YYYYMMDDHH (Bearer secret, simpan sebagai .txt.gz).

Format baris:
  P|<epoch ms>|<SYM>:<harga>:<OI koin>:<funding>:<volume 24j USDT>:<%24j desimal>|...
  T|<SYM>|<5m|15m>|<menit epoch>:<taker buy>:<taker sell>,...   (bar yang sudah selesai saja)
SYM tanpa akhiran USDT. OI USD = OI koin x harga.

Pakai:
  python3 flow_read.py file1.txt.gz [file2 ...]      -> ringkasan
  from flow_read import load; snap, taker = load([...])
"""
import gzip
import sys

import pandas as pd


def _lines(paths):
    for p in paths:
        op = gzip.open if str(p).endswith(".gz") else open
        with op(p, "rt", encoding="utf8") as f:
            for ln in f:
                ln = ln.strip()
                if ln:
                    yield ln


def load(paths):
    snap, tk = [], []
    for ln in _lines(paths):
        parts = ln.split("|")
        if parts[0] == "P" and len(parts) >= 3:
            t = int(parts[1])
            for r in parts[2:]:
                f = r.split(":")
                if len(f) != 6:
                    continue
                s, last, hold, fund, vol, chg = f
                snap.append((t, s, float(last), float(hold), float(fund or "nan"), float(vol), float(chg or "nan")))
        elif parts[0] == "T" and len(parts) == 4:
            s, per = parts[1], parts[2]
            for b in parts[3].split(","):
                m, buy, sell = b.split(":")
                tk.append((int(m) * 60_000, s, per, float(buy), float(sell)))
    snap = pd.DataFrame(snap, columns=["t", "sym", "last", "oi_coin", "funding", "vol24_usdt", "chg24"])
    if len(snap):
        snap["oi_usd"] = snap.oi_coin * snap["last"]
        snap = snap.drop_duplicates(["t", "sym"]).sort_values(["sym", "t"]).reset_index(drop=True)
    tk = pd.DataFrame(tk, columns=["t", "sym", "period", "buy", "sell"])
    if len(tk):
        # rotasi + koin panas bisa tumpang tindih antar-run: satu bar = satu baris
        tk = tk.drop_duplicates(["t", "sym", "period"], keep="last").sort_values(["sym", "period", "t"]).reset_index(drop=True)
        tot = tk.buy + tk.sell
        tk["buy_ratio"] = tk.buy / tot.where(tot > 0)
    return snap, tk


if __name__ == "__main__":
    s, k = load(sys.argv[1:])
    print(f"snapshot: {len(s)} baris, {s.t.nunique() if len(s) else 0} waktu, {s.sym.nunique() if len(s) else 0} simbol")
    print(f"taker: {len(k)} bar, {k.sym.nunique() if len(k) else 0} simbol")
    if len(s):
        print(s.groupby("sym").oi_usd.last().sort_values(ascending=False).head(10))

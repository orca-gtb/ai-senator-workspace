"""Sebastian Lab Batch 2 — H1 short A0B0C0D1E1 hanya saat BTC 1D close < EMA50 1D. Aturan: PREREG_batch2.md.

  python3 lab_b2.py            # SEKALI: H1 + pendamping, tulis hasil/lab_b2.json
Menolak jalan kalau PREREG_batch2.md belum DIKUNCI, berkas berbeda dari HEAD, atau hasil sudah ada.
"""
import os, sys, json, subprocess, numpy as np, pandas as pd
import lab_engine as E, lab_select as S
from ind import ema, resample

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "hasil", "lab_b2.json")
BLOCKS = ["bersih", "disc", "val", "hold"]
DAY = 86_400_000
PASS = dict(n=80, exp=0.15, PF=1.3, beat=0.15, maxDD=25.0, pos_month=0.70, month_min_n=10, month_share=0.40)

def guard():
    pre = os.path.join(HERE, "PREREG_batch2.md")
    if "STATUS: DIKUNCI" not in open(pre).read(): sys.exit("PREREG_batch2.md belum DIKUNCI.")
    files = [pre, "lab_b2.py", "lab_engine.py", "lab_select.py"]
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *files], cwd=HERE).returncode:
        sys.exit("PREREG/mesin berbeda dari HEAD: commit dulu.")
    if os.path.exists(OUT): sys.exit(f"{OUT} sudah ada: Batch 2 hanya boleh dijalankan SEKALI.")
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()

def regime():
    """{T0: True jika rezim-bear}. Candle 1D yang selesai tepat di T0 = hari UTC sebelumnya."""
    b4 = pd.read_pickle(os.path.join(E.LAB, "btc4h_2024.pkl"))
    d = resample(b4, DAY); n = b4.assign(k=b4.t // DAY * DAY).groupby("k").size().reindex(d.t).to_numpy()
    if (n[:-1] != 6).any(): sys.exit("candle 1D BTC tidak lengkap")
    e = ema(d.c.to_numpy(float), 50)
    return {int(t) + DAY: bool(c < x) for t, c, x in zip(d.t, d.c, e)}

def month_table(g):
    g = g.assign(m=pd.to_datetime(g.T0, unit="ms").dt.strftime("%Y-%m"))
    t = g.groupby("m").R.agg(trade="count", exp="mean", total="sum").reset_index()
    t["exp"] = t.exp.round(3); t["total"] = t.total.round(2); return t

def evaluate(rows, have, arm, k, days_ok):
    """rows semua koin satu versi; kandidat daftar k; kontrol 5 seed; hanya hari di days_ok."""
    mine, ctl = [], []
    for per in BLOCKS:
        r, h = rows[per], have[per]
        sets = {T0: v for T0, v in S.cand_sets(arm, per, h)[k].items() if T0 in days_ok}
        r = r[r.T0.isin(list(days_ok))]
        key = pd.Series(list(zip(r.sym, r.T0)), index=r.index)
        ck = {(s, T0) for T0, (c, _) in sets.items() for s in c}
        mine.append(r[key.isin(ck)])
        for sd in S.SEEDS:
            ctl.append(r[key.isin(set(S.control_days(sets, sd, k)))])
    mine = pd.concat(mine, ignore_index=True); ctl = pd.concat(ctl, ignore_index=True)
    s = S.stats(mine); c = S.stats(ctl)
    s["ktrl_n"], s["ktrl_exp"] = c.get("n", 0), c.get("exp")
    s["selisih"] = round(s["exp"] - c["exp"], 3) if s.get("n") and c.get("n") else None
    return s, month_table(mine), mine

def h1_checks(s, mt):
    elig = mt[mt.trade >= PASS["month_min_n"]]
    pos = float((elig.total > 0).mean()) if len(elig) else 0.0
    tot = s.get("total", 0) or 0
    share = float(mt.total.max() / tot) if tot > 0 else None
    ck = {"n>=80": s.get("n", 0) >= PASS["n"],
          "exp>=+0.15": (s.get("exp") or -9) >= PASS["exp"],
          "PF>=1.3": (s.get("PF") or 0) >= PASS["PF"],
          "kontrol>=+0.15": (s.get("selisih") if s.get("selisih") is not None else -9) >= PASS["beat"],
          "maxDD<=25": (s.get("maxDD") if s.get("maxDD") is not None else 99) <= PASS["maxDD"],
          "bulan_positif>=70%": pos >= PASS["pos_month"],
          "bulan_maks<=40%": share is not None and share <= PASS["month_share"]}
    return ck, all(ck.values()), {"bulan_dihitung": int(len(elig)), "bulan_positif": int((elig.total > 0).sum()),
                                  "porsi_positif": round(pos, 3), "porsi_bulan_maks": None if share is None else round(share, 3)}

def main():
    head = guard()
    reg = regime()
    T0s = {p: E.days(p) for p in BLOCKS}
    missing = [t for p in BLOCKS for t in T0s[p] if t not in reg]
    if missing: sys.exit(f"rezim tidak ada untuk {len(missing)} hari")
    bear = {t for p in BLOCKS for t in T0s[p] if reg[t]}; bull = {t for p in BLOCKS for t in T0s[p] if not reg[t]}
    rs, hs, rl, hl = {}, {}, {}, {}
    for per in BLOCKS:
        r, h = E.run("short", per, [(0, 0, 0, 1)]); rs[per], hs[per] = r[r.D == 1], h
        r, h = E.run("long", per, [(0, 0, 1)]); rl[per], hl[per] = r[r.D == 0], h
    s_bear, m_bear, tr = evaluate(rs, hs, "short", 0, bear)
    ck, ok, info = h1_checks(s_bear, m_bear)
    s_bull, m_bull, _ = evaluate(rs, hs, "short", 0, bull)
    s_long, m_long, trl = evaluate(rl, hl, "long", 2, bear | bull)
    res = {"commit": head, "hari": {"bear": len(bear), "bull": len(bull)},
           "H1": {"versi": "A0B0C0D1E1 @ BTC 1D < EMA50", **s_bear, "cek": ck, "LOLOS": ok, **info, "bulanan": m_bear.to_dict("records")},
           "pendamping_short_bull": {"versi": "A0B0C0D1E1 @ BTC 1D >= EMA50", **s_bull, "bulanan": m_bull.to_dict("records")},
           "pendamping_long": {"versi": "K2A0B0C1D0 semua hari", **s_long, "bulanan": m_long.to_dict("records")}}
    tr.to_pickle(os.path.join(E.LAB, "b2_trades_h1.pkl")); trl.to_pickle(os.path.join(E.LAB, "b2_trades_long.pkl"))
    json.dump(res, open(OUT, "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))

if __name__ == "__main__": main()

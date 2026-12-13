"""v5: modul LONG dengan tanda akumulasi A1-A8. Lihat PREREG_v5.md (dikunci 13 Des 2026).
Butuh cache data/ (v1.py fetch <tag> + stage1.py <tag>) dan akses api.bitget.com untuk rwa.json/BTC.
  python3 v5_long.py secondary     # v3 + oos + fresh (sudah pernah dipakai), plus ablasi & jam
  python3 v5_long.py test          # vonis utama di blok v4, SEKALI
  python3 v5_long.py desc          # deskriptif: kelompok 24h% & 7D (B2), tidak mengubah vonis
Kandidat: v1_cands_<tag>.json (daftar lama). Bila Tahap 2 menghasilkan v2b_cands_<tag>.json, file itu dipakai (kandidat utama B2).
"""
import os, sys, json, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "explore"))
from bitget import DATA
from v1 import prep, H
from ind import atr, ema
from v1_report import stats
from v1_eval import checks
from regime import regime_at
from v4_cap_exit import exit_v, VARIANTS, rwa_set, btc4h_long, avg_win

M5 = 300_000
RULES = ["A1", "A2", "A3", "A4", "A5", "A6", "A8"]
WINDOWS = [("06-09", 6, 9), ("13-14", 13, 14), ("17-19.30", 17, 19.5), ("21-23", 21, 23)]

def meta(tag):
    return json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))

def cands(tag):
    p2 = os.path.join(DATA, f"v2b_cands_{tag}.json")
    if os.path.exists(p2): return json.load(open(p2)), "B2"
    return json.load(open(os.path.join(DATA, f"v1_cands_{tag}.json"))), "lama"

from functools import lru_cache

@lru_cache(maxsize=1024)
def _h1(sym, tag):
    m = meta(tag); p = os.path.join(DATA, f"{sym}_1H_{m['start']}_{m['end']}.pkl")
    if not os.path.exists(p): return None
    h1 = pd.read_pickle(p).reset_index(drop=True)
    return h1, ema(h1.c.to_numpy(), 21), ema(h1.c.to_numpy(), 200), h1.q.rolling(24).sum().to_numpy()

def h1_context(sym, tag, t):
    """EMA21/EMA200 1H dan perputaran 24 jam pada bar 1H terakhir yang SUDAH selesai saat tiap close 5m."""
    x = _h1(sym, tag)
    if x is None: return None
    h1, e21, e200, turn = x
    k = np.searchsorted(h1.t.to_numpy(), t + M5 - H, side="right") - 1   # bar 1H yang close <= close 5m
    ok = k >= 200
    kk = np.clip(k, 0, None)
    return {"up1h": np.where(ok, e21[kk] > e200[kk], False), "turn": np.where(k >= 24, turn[kk], 0.0)}

def masks(d, T, ctx):
    t, o, h, l, c, q, e21, e200 = d["t"], d["o"], d["h"], d["l"], d["c"], d["q"], d["e21"], d["e200"]
    n = len(c); close_t = t + M5; a = d["atr"]; body = np.abs(c - o)
    base = (close_t > T + H) & (close_t <= T + 17 * H)
    base &= (e21 > e200) & ((e21 - e200) / c <= 0.015) & (np.r_[np.nan, d["bbr"][:-1]] <= 40)
    trig = (c > o) & (c > e21) & (body >= 0.2 * a) & (body <= 1.0 * a) & (d["vr"] >= 2.0)
    side = np.sign(c - e21); flips = np.r_[0, (side[1:] != side[:-1]).astype(int)]
    A = {}
    A["A1"] = pd.Series(flips).rolling(24).sum().shift(1).fillna(0).to_numpy() >= 3
    qs = pd.Series(q); A["A2"] = (qs.rolling(5).mean() / qs.rolling(20).mean()).shift(1).to_numpy() <= 0.70
    lowmin = pd.Series(l).rolling(12).min().shift(1).to_numpy()
    above = pd.Series((e21 > e200).astype(int)).rolling(12).min().shift(1).to_numpy() == 1
    A["A3"] = (lowmin <= e200 * 1.003) & above
    A["A4"] = e200 > np.r_[np.full(50, np.inf), e200[:-50]]
    A["A5"] = ctx["up1h"]
    A["A6"] = ctx["turn"] >= 5e6
    A["A8"] = pd.Series(h).rolling(576, min_periods=1).max().to_numpy() <= 1.25 * c
    base[:250] = False
    return base & trig, A

def run(tag, exits):
    cd, kind = cands(tag); rwa = rwa_set()
    jobs = [("long", c) for c in cd["long"]] + [("ctrl_long", c) for c in cd["ctrl"]]
    jobs = [j for j in jobs if j[1]["sym"] not in rwa]
    def one(job):
        grp, c = job
        if kind == "B2":   # 5m kontinu (m5store), jendela [T-34j, T+90j) sama dengan berkas lama; lihat PREREG_v5b_B2.md
            import m5store
            from v6_windows import prep5
            w = m5store.window(c["sym"], tag, c["T"])
            if w is None or len(w) < 500: return []
            d = prep5(w); d["q"] = w.q.to_numpy(dtype=float)
        else:
            try: d = prep(c["sym"], c["T"])
            except Exception: return []
            if d is None: return []
            d["atr"] = atr(d["h"], d["l"], d["c"])
            m5 = pd.read_pickle(os.path.join(DATA, f"{c['sym']}_5m_{c['T'] - 34 * H}_{c['T'] + 90 * H}.pkl"))  # file yang sama dgn prep()
            d["q"] = m5.q.to_numpy(dtype=float)
            if len(d["q"]) != len(d["c"]): return []
        ctx = h1_context(c["sym"], tag, d["t"])
        if ctx is None: return []
        base, A = masks(d, c["T"], ctx); out = []
        # utama = semua A; ablasi = semua kecuali satu
        sets = {"SEMUA": RULES, **{f"tanpa_{r}": [x for x in RULES if x != r] for r in RULES}}
        for name, rs in sets.items():
            ok = base.copy()
            for r in rs: ok &= A[r]
            for i in np.flatnonzero(ok):
                first = exit_v(d, i, 1, *VARIANTS["X1"])
                if not first: continue
                for ex in exits:
                    r = first if ex == "X1" else exit_v(d, i, 1, *VARIANTS[ex])
                    out.append({"per": tag, "kand": kind, "grp": grp, "set": name, "exit": ex, "sym": c["sym"], "T": c["T"],
                                "ch24": c.get("ch24"), "ch7d": c.get("ch7d"), **r})
                break
        return out
    with ThreadPoolExecutor(8) as ex: rows = sum(ex.map(one, jobs), [])
    df = pd.DataFrame(rows)
    if df.empty: return df
    df["btc"] = regime_at(df.entry_t.to_numpy(), btc4h_long())
    df = df[df.btc > 0]                                    # gerbang: long hanya saat BTC bull
    hr = ((df.entry_t // 60_000 + 7 * 60) % 1440) / 60     # jam WIB
    df["jendela"] = "lainnya"
    for name, a, b in WINDOWS: df.loc[(hr >= a) & (hr < b), "jendela"] = name
    return df

def summ(g):
    s = stats(g.sort_values("entry_t").R); s["avg_win"] = avg_win(g.R); return s

def exits_to_run():
    p = os.path.join(DATA, "v4_insample.json")
    ch = json.load(open(p)).get("pilihan") if os.path.exists(p) else None
    return ["X1"] + ([ch] if ch else [])

def verdict(df, ex):
    t = df[(df.grp == "long") & (df.set == "SEMUA") & (df.exit == ex)]; c = df[(df.grp == "ctrl_long") & (df.set == "SEMUA") & (df.exit == ex)]
    s, sc = summ(t), summ(c); ck = checks(s, sc); ck["avg_win>=2R"] = s.get("avg_win", 0) >= 2.0
    other = all(v for k, v in ck.items() if k != "n>=60")
    v = "LOLOS" if all(ck.values()) else ("INDIKATIF" if other and s["n"] >= 30 else ("BELUM CUKUP DATA" if s["n"] < 30 else "GAGAL"))
    return {"exit": ex, "vonis": v, "strategi": s, "kontrol": sc, "cek": ck,
            "per_jendela": {k: summ(g) for k, g in t.groupby("jendela")},
            "ablasi": {k: summ(g) for k, g in df[(df.grp == "long") & (df.exit == ex)].groupby("set")}}

if __name__ == "__main__":
    cmd = sys.argv[1]; ex = exits_to_run()
    if cmd == "secondary":
        df = pd.concat([run(t, ex) for t in ["v3", "oos", "fresh"]])
        res = [verdict(df, e) for e in ex]; out = os.path.join(DATA, "v5_secondary.json")
    elif cmd == "test":
        out = os.path.join(DATA, "v5_test.json")
        if os.path.exists(out): sys.exit("v5_test.json sudah ada: uji utama hanya boleh dijalankan SEKALI.")
        df = run("v4", ex); res = [verdict(df, e) for e in ex]
    elif cmd == "desc":
        # Deskriptif saja (PREREG_v5b_B2: kelompok 24h% & 7D). Hitung ulang deterministik; vonis tidak berubah.
        out = os.path.join(DATA, "v5_desc.json"); res = {}
        def b24(x): return "?" if x is None or x != x else ("-3..0%" if x < 0 else "0..+5%" if x < .05 else "+5..+15%" if x < .15 else ">=+15%")
        def b7(x): return "?" if x is None or x != x else ("turun dalam" if x <= -.15 else "habis rally" if x >= .15 else "netral")
        for name, tags in [("sekunder", ["v3", "oos", "fresh"]), ("v4", ["v4"])]:
            df = pd.concat([run(t, ["X1"]) for t in tags]); t = df[(df.grp == "long") & (df.set == "SEMUA")].copy()
            t["g24"] = t.ch24.map(b24); t["g7"] = t.ch7d.map(b7)
            res[name] = {"cek_sama_dengan_vonis": summ(t), "per_24h": {k: summ(g) for k, g in t.groupby("g24")},
                         "per_7d": {k: summ(g) for k, g in t.groupby("g7")}}
    else: sys.exit(__doc__)
    print(json.dumps(res, indent=1, default=str)); json.dump(res, open(out, "w"), indent=1, default=str)

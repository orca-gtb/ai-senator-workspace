"""v6: kandidat SHORT di 3 jendela WIB. Lihat PREREG_v6.md (dikunci 13 Des 2026 sebelum simulasi).

  python3 v6_windows.py fetch <tag>   # kandidat + unduh 5m (gabungan rentang per simbol), tag: v3 oos fresh disc v4
  python3 v6_windows.py sim <tag>     # simulasi per kandidat -> data/v6_<tag>.pkl
  python3 v6_windows.py report        # deskriptif 4 periode lama
  python3 v6_windows.py test          # vonis blok v4, SEKALI
"""
import os, sys, json, random, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "explore"))
from bitget import DATA
from ind import ema, rsi, resample, atr
from regime import regime_at
from diag_core import entries
from v4_cap_exit import exit_v, btc4h_long, rwa_set, VARIANTS
from v1_report import stats
from v1_eval import checks

H, D, M5 = 3_600_000, 86_400_000, 300_000
DAYS = 75
# offset jam dari T hari itu (T = 23:00 UTC = 06:00 WIB) -> label WIB. 13.0 = setengah bar 19:00-19:30 (1H 12:00 UTC).
HOURS = {0: "06", 1: "07", 2: "08", 7: "13", 11: "17", 12: "18", 13: "19h"}
VAR = {"W0": ["06"], "F1": ["06", "07", "08"], "F2": ["13"], "F3": ["17", "18", "19h"],
       "ALL": ["06", "07", "08", "13", "17", "18", "19h"]}

def meta(tag):
    return json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))

def bear_relevant(decides, h4):
    """True bila ada close 5m di jendela (decide, decide+16j] dengan BTC 4H bear (gerbang short)."""
    out = []
    for dt in decides:
        grid = np.arange(dt + M5, dt + 16 * H + 1, M5)
        out.append(bool((regime_at(grid, h4) < 0).any()))
    return np.array(out)

def cands(tag, h4):
    """Semua kandidat (bar 1H turun >=2%) di jam-jam HOURS, crypto saja, umur >=35 hari, RSI 4H > 20."""
    m = meta(tag); END, START = m["end"], m["start"]; rwa = rwa_set()
    Ts = [END - (DAYS - k) * D - H for k in range(DAYS)]
    rows, pool = [], {}
    for s in m["symbols"]:
        sym = s["symbol"]
        if sym in rwa: continue
        p = os.path.join(DATA, f"{sym}_1H_{START}_{END}.pkl")
        if not os.path.exists(p): continue
        h1 = pd.read_pickle(p)
        if len(h1) < 900: continue
        h4s = resample(h1, 4 * H); r4 = rsi(h4s.c.to_numpy()); first = h1.t.iat[0]
        idx = dict(zip(h1.t, range(len(h1))))
        for T in Ts:
            for off, lab in HOURS.items():
                a = T + off * H
                if first > a - 35 * D or a not in idx: continue
                b = h1.iloc[idx[a]]
                if b.o <= 0: continue
                k = h4s.t.searchsorted(a, side="right") - 2; r = r4[k] if k >= 0 else 50
                dn, up = (b.o - b.l) / b.o >= 0.02, (b.h - b.o) / b.o >= 0.02
                dec = a + (H // 2 if lab == "19h" else H)
                info = {"sym": sym, "T": int(T), "a": int(a), "dec": int(dec), "jam": lab}
                if dn and r > 20: rows.append(info)          # 19h: disaring ulang dengan 5m saat simulasi
                elif not dn and not up: pool.setdefault((a, lab), []).append(info)
    df = pd.DataFrame(rows)
    decs = sorted(set(df.dec)); rel = dict(zip(decs, bear_relevant(decs, h4)))
    df["rel"] = df.dec.map(rel)
    ctrl = pd.DataFrame()
    if tag == "v4":   # kontrol acak: non-kandidat di jam yang sama, jumlah sama (hanya untuk vonis)
        rnd = random.Random(7); cr = []
        for (a, lab), g in df[df.rel].groupby(["a", "jam"]):
            pl = pool.get((a, lab), []); cr += rnd.sample(pl, min(len(g), len(pl)))
        ctrl = pd.DataFrame(cr)
        if len(ctrl): ctrl["rel"] = True
    return df, ctrl

def fetch(tag):
    """Kandidat + kontrol, lalu pastikan 5m kontinu tersedia (m5store, dipakai bersama B2/v5)."""
    import m5store
    h4 = btc4h_long(); df, ctrl = cands(tag, h4)
    print(tag, "kandidat", len(df), "relevan(bear)", int(df.rel.sum()), "kontrol", len(ctrl), flush=True)
    df.to_pickle(os.path.join(DATA, f"v6_cands_{tag}.pkl")); ctrl.to_pickle(os.path.join(DATA, f"v6_ctrl_{tag}.pkl"))
    m5store.fetch(tag)

def prep5(m5):
    t, o, h, l, c, q = (m5[k].to_numpy(dtype=float) for k in "tohlcq")
    e21, e200 = ema(c, 21), ema(c, 200)
    cs = pd.Series(c); mid = cs.rolling(21).mean(); sd = cs.rolling(21).std(ddof=0)
    bbw = pd.Series((3 * sd / mid).to_numpy())
    return dict(t=t, o=o, h=h, l=l, c=c, e21=e21, e200=e200, bbu=(mid + 1.5 * sd).to_numpy(), bbl=(mid - 1.5 * sd).to_numpy(),
                bbr=bbw.rolling(144).rank(pct=True).to_numpy() * 100,
                vr=(pd.Series(q) / pd.Series(q).rolling(20).mean().shift(1)).to_numpy(), atr=atr(h, l, c))

def sim_one(r, tag):
    """Hasil satu kandidat: st = nodata / bukan / none / entry (entry bisa saat BTC bull = kandidat habis tanpa posisi)."""
    import m5store
    w = m5store.window(r["sym"], tag, r["a"])
    if w is None or len(w) < 500: return {"st": "nodata"}
    if r["jam"] == "19h":   # setengah bar 19:00-19:30 WIB: konfirmasi turun >=2% dari 6 bar 5m pertama
        hb = w[(w.t >= r["a"]) & (w.t < r["a"] + H // 2)]
        if len(hb) < 6 or (hb.o.iat[0] - hb.l.min()) / hb.o.iat[0] < 0.02: return {"st": "bukan"}
    d = prep5(w)
    for i in entries(d, r["dec"] - H, -1, 1, 0):      # jendela: close > dec, <= dec + 16 jam
        x = exit_v(d, i, -1, *VARIANTS["X1"])
        if x: return {"st": "entry", **x}
    return {"st": "none"}

def sim(tag):
    h4 = btc4h_long()
    out = {}
    for kind in ("cands", "ctrl"):
        df = pd.read_pickle(os.path.join(DATA, f"v6_{kind}_{tag}.pkl"))
        if not len(df): out[kind] = df; continue
        rel = df[df.rel]
        def one(item):
            sym, g = item
            return [{**r, **sim_one(r, tag)} for r in g.to_dict("records")]
        with ThreadPoolExecutor(8) as ex: rows = sum(ex.map(one, rel.groupby("sym")), [])
        res = pd.DataFrame(rows)
        nonrel = df[~df.rel].assign(st="bull")      # seluruh jendela BTC bull: tidak mungkin short
        res = pd.concat([res, nonrel], ignore_index=True)
        e = res.st == "entry"
        res.loc[e, "btc"] = regime_at(res.loc[e, "entry_t"].astype("int64").to_numpy(), h4)
        out[kind] = res
        print(tag, kind, res.st.value_counts().to_dict(), flush=True)
    pd.to_pickle(out, os.path.join(DATA, f"v6_{tag}.pkl"))

def dedupe(res, hours):
    """Satu simbol satu urusan: kandidat baru diabaikan selama kandidat/posisi sebelumnya masih aktif. Return trade (BTC bear)."""
    g = res[res.jam.isin(hours) & (res.st != "bukan")].sort_values(["dec", "sym"])
    busy, keep = {}, []
    for r in g.itertuples():
        if r.dec < busy.get(r.sym, 0): continue
        if r.st == "entry":
            busy[r.sym] = r.exit_t if r.btc < 0 else r.entry_t      # bull: kandidat habis saat pemicu muncul
            if r.btc < 0: keep.append(r.Index)
        else: busy[r.sym] = r.dec + 16 * H                         # tanpa entry / tanpa data: aktif sampai jendela habis
    return res.loc[keep]

def summ(t):
    s = stats(t.sort_values("entry_t").R) if len(t) else {"n": 0}
    w = t.R[t.R > 0]
    s["avg_win"] = round(float(w.mean()), 2) if len(w) else 0.0
    s["R_per_hari"] = round(float(t.R.sum()) / DAYS, 2) if len(t) else 0.0
    return s

def table(tag):
    res = pd.read_pickle(os.path.join(DATA, f"v6_{tag}.pkl"))["cands"]; rows = []; tr = {}
    for v, hrs in VAR.items():
        tr[v] = dedupe(res, hrs); rows.append({"periode": tag, "varian": v, **summ(tr[v])})
    for lab in HOURS.values():   # deskriptif per jam, atribusi dari ALL
        t = tr["ALL"][tr["ALL"].jam == lab]; rows.append({"periode": tag, "varian": f"jam {lab}", **summ(t)})
    return pd.DataFrame(rows), tr

COLS = ["periode", "varian", "n", "win", "exp", "PF", "maxDD", "avg_win", "R_per_hari"]

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "fetch": fetch(sys.argv[2])
    elif cmd == "sim": sim(sys.argv[2])
    elif cmd == "report":
        t = pd.concat([table(x)[0] for x in ["v3", "oos", "fresh", "disc"]])
        print(t[[c for c in COLS if c in t]].to_string(index=False))
        t.to_json(os.path.join(DATA, "v6_report.json"), orient="records", indent=1)
    elif cmd == "test":
        out = os.path.join(DATA, "v6_test.json")
        if os.path.exists(out): sys.exit("v6_test.json sudah ada: vonis hanya boleh dijalankan SEKALI.")
        tab, tr = table("v4"); allt, w0 = tr["ALL"], tr["W0"]
        ctrl = dedupe(pd.read_pickle(os.path.join(DATA, "v6_v4.pkl"))["ctrl"], VAR["ALL"])
        s, sc = summ(allt), summ(ctrl)
        key = lambda x: set(zip(x.sym, x.entry_t))
        extra = allt[[k not in key(w0) for k in zip(allt.sym, allt.entry_t)]]; se = summ(extra)
        ck = checks(s, sc)
        ck["tambahan exp>+0.10"] = se.get("exp", -9) > 0.10
        ck["tambahan PF>=1.2"] = (se.get("PF") or 0) >= 1.2
        ck["tambahan n>=30"] = se.get("n", 0) >= 30
        ck["R/hari ALL > W0"] = s["R_per_hari"] > summ(w0)["R_per_hari"]
        other = all(v for k, v in ck.items() if k != "n>=60")
        v = "LOLOS" if all(ck.values()) else ("INDIKATIF" if other and s["n"] >= 30 else ("BELUM CUKUP DATA" if s["n"] < 30 else "GAGAL"))
        res = {"vonis": v, "ALL": s, "W0": summ(w0), "tambahan": se, "kontrol": sc, "cek": ck, "tabel": tab.to_dict("records")}
        print(tab[[c for c in COLS if c in tab]].to_string(index=False)); print(json.dumps({k: res[k] for k in ("vonis", "cek")}, indent=1, default=str))
        json.dump(res, open(out, "w"), indent=1, default=str)

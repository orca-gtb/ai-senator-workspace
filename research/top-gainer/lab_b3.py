"""Sebastian Lab Batch 3 — skor entry 0–10, maks 3 posisi, exit ATR/TP/stepped lock, modul crash, baseline demo #1. Aturan: PREREG_batch3.md.

  python3 lab_b3.py sinyal      # bangun tabel sinyal semua koin-hari (boleh diulang; tidak menghitung hasil)
  python3 lab_b3.py cek         # cek mekanik: jumlah sinyal, tanpa angka performa
  python3 lab_b3.py uji         # SEKALI: simulasi portofolio, kontrol, kriteria -> hasil/lab_b3.json
`uji` menolak jalan kalau PREREG_batch3.md belum DIKUNCI, berkas berbeda dari HEAD, atau hasil sudah ada.
"""
import os, sys, json, subprocess, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from numba import njit
import lab_engine as E, lab_select as S
from ind import ema, rsi, resample

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "hasil", "lab_b3.json")
LAB = E.LAB; H, D, M5, M15 = E.H, E.D, E.M5, E.M15
BLOCKS = ["bersih", "disc", "val", "hold"]
E.PERIODS["b3"] = ("2025-02-01", "2026-11-30")          # jendela muat data saja (runtime), berkas engine tidak diubah
FEE2, SLIP = 0.0012, 0.0005
WIB = 7 * H
CAP = 3
PASS = dict(n=100, exp=0.15, PF=1.3, beat=0.15, maxDD=25.0, q_pos=0.60, q_min_n=10, day=0.15, month=0.40)
SEEDS = [1, 2, 3, 4, 5]
SIG_P = os.path.join(LAB, "b3_sig.pkl"); BASE_P = os.path.join(LAB, "b3_base.pkl"); CRASH_P = os.path.join(LAB, "b3_crash.pkl")

# ------------------------------------------------------------------ BTC 4H (riwayat panjang) dan hari
def btc4():
    b = pd.read_pickle(os.path.join(LAB, "btc4h_2024.pkl"))
    c = b.c.to_numpy(float)
    return dict(t=b.t.to_numpy(np.int64), above200=c > ema(c, 200), e21_50=ema(c, 21) > ema(c, 50))

def all_days():
    return {T0: per for per in BLOCKS for T0 in E.days(per)}

# ------------------------------------------------------------------ exit (numba)
@njit(cache=True)
def exit_sim(t, o, h, l, c, atr, i, price, sl, side, mode, hold_h=48):
    """mode 0: trailing 2xATR14 mulai +1R bersih; mode 1: TP +2R bersih; mode 2: stepped lock (+kR -> kunci +(k-1)R, k>=2).
    Hold hold_h jam dari close bar entry."""
    dist = (price - sl) / price * side
    N = 1.0 / (dist + FEE2); ee = price * (1 + side * SLIP)
    tp = ee * (1 + side * (2 + N * FEE2) / N)
    stop = sl; active = False; ext = ee; t_end = t[i] + M5 + hold_h * H; lock = 0
    xp = c[len(t) - 1]; xt = t[len(t) - 1] + M5; why = 3
    for j in range(i + 1, len(t)):
        if t[j] >= t_end:
            xp = c[j - 1]; xt = t[j]; why = 2; break
        if (side > 0 and l[j] <= stop) or (side < 0 and h[j] >= stop):
            xp = min(stop, o[j]) if side > 0 else max(stop, o[j]); xt = t[j] + M5; why = 1 if active else 0; break
        if mode == 1:
            if (side > 0 and h[j] >= tp) or (side < 0 and l[j] <= tp):
                xp = max(tp, o[j]) if side > 0 else min(tp, o[j]); xt = t[j] + M5; why = 4; break
        elif mode == 2:
            fav = h[j] / ee - 1 if side > 0 else 1 - l[j] / ee
            k = int(np.floor(N * fav - N * FEE2))
            if k >= 2 and k - 1 > lock:
                lock = k - 1; active = True
                lp = ee * (1 + side * (lock + N * FEE2) / N)
                stop = max(stop, lp) if side > 0 else min(stop, lp)
        else:
            fav = h[j] / ee - 1 if side > 0 else 1 - l[j] / ee
            if N * fav - N * FEE2 >= 1.0: active = True
            if active:
                if side > 0:
                    ext = max(ext, h[j]); stop = max(stop, ext - 2 * atr[j])
                else:
                    ext = min(ext, l[j]); stop = min(stop, ext + 2 * atr[j])
    xe = xp * (1 - side * SLIP)
    return N * ((xe / ee - 1) * side) - N * FEE2, xt, why
WHY = {0: "sl", 1: "trail/lock", 2: "hold", 3: "data_habis", 4: "tp"}

# ------------------------------------------------------------------ komponen skor
def speed_pts(t, o5, h5, l5, start, side):
    """Kecepatan 1%->2% di bar 1H [start, start+1H) dari bar 5m: 2 jika <=15 mnt, 1 jika <=30 mnt."""
    a, b = np.searchsorted(t, [start, start + H])
    if b - a < 10: return 0
    op = o5[a]
    if side > 0: x1, x2 = np.flatnonzero(h5[a:b] >= op * 1.01), np.flatnonzero(h5[a:b] >= op * 1.02)
    else: x1, x2 = np.flatnonzero(l5[a:b] <= op * 0.99), np.flatnonzero(l5[a:b] <= op * 0.98)
    if not len(x1) or not len(x2): return 0
    m = (x2[0] - x1[0]) * 5
    return 2 if m <= 15 else (1 if m <= 30 else 0)

def bar_scores(d, B4):
    """Skor per bar 5m TANPA komponen kecepatan, untuk long dan short. Waktu keputusan = close bar."""
    t = d["t"]; ts = t + M5
    k1 = E.last_closed(d["h1t"], ts, H); r1 = np.where(k1 >= 0, d["h1rsi"][np.maximum(k1, 0)], 50.0)
    k15 = E.last_closed(d["t15"], ts, M15); p15 = np.where(k15 >= 0, d["pct15"][np.maximum(k15, 0)], 100.0)
    p15 = np.nan_to_num(p15, nan=100.0)
    vr = np.nan_to_num(d["vr"], nan=0.0)
    kb = E.last_closed(B4["t"], ts, 4 * H); kb = np.maximum(kb, 0)
    a200, a2150 = B4["above200"][kb], B4["e21_50"][kb]
    sq = np.where(p15 <= 20, 2, np.where(p15 <= 40, 1, 0)); vol = np.where(vr >= 3, 2, np.where(vr >= 2, 1, 0))
    rl = np.where((r1 >= 55) & (r1 <= 60), 2, np.where(((r1 >= 50) & (r1 < 55)) | ((r1 > 60) & (r1 <= 65)), 1, 0))
    rs = np.where((r1 >= 40) & (r1 <= 45), 2, np.where(((r1 >= 35) & (r1 < 40)) | ((r1 > 45) & (r1 <= 50)), 1, 0))
    bl = a200.astype(int) + a2150.astype(int); bs = (~a200).astype(int) + (~a2150).astype(int)
    return (rl + sq + vol + bl).astype(np.int8), (rs + sq + vol + bs).astype(np.int8), vr

def prep(sym):
    d = E.series(sym, "b3", _G["btc4_lab"], _G["br"])
    if d is None: return None
    m15c = resample(pd.DataFrame({k: d[k] for k in "tohlc"} | {"q": np.zeros(len(d["t"]))}), M15).c.astype(float)
    sd = m15c.rolling(21).std(ddof=0); mid = m15c.rolling(21).mean()
    d["pct15"] = (pd.Series((3 * sd / mid).to_numpy()).rolling(96).rank(pct=True) * 100).to_numpy()
    cs = pd.Series(d["c"]); d["bbu"] = (cs.rolling(21).mean() + 1.5 * cs.rolling(21).std(ddof=0)).to_numpy()
    sg = np.sign(d["e21"] - d["e200"]); age = np.zeros(len(sg), np.int64)
    for k in range(1, len(sg)): age[k] = age[k - 1] + 1 if sg[k] == sg[k - 1] else 0
    d["age"] = age
    return d

def sl_b0(d, i, side):
    if side > 0: return d["l"][i - 11:i + 1].min() * 0.998
    return max(d["h"][i - 11:i + 1].max(), d["e200"][i]) * 1.002

# ------------------------------------------------------------------ per koin: sinyal skor, baseline, crash
def demo_long_signals(d, B4):
    """Hunter demo #1 long: T0 + S1, BTC 4H > EMA200 (PREREG_v3 / explore/diag_core.py)."""
    t, o, c, e21, e200, l = d["t"], d["o"], d["c"], d["e21"], d["e200"], d["l"]
    gap = (e21 - e200) / c; bbr_prev = np.r_[np.nan, d["bbr"][:-1]]
    touch = pd.Series(l - e21).rolling(6).min().shift(1).to_numpy() <= 0
    ok = (e21 > e200) & (gap <= 0.015) & (bbr_prev <= 40) & touch & (c > o) & (c > d["bbu"]) & (np.nan_to_num(d["vr"]) >= 2)
    ok &= d["age"] <= 288; ok[:250] = False
    kb = np.maximum(E.last_closed(B4["t"], t + M5, 4 * H), 0); ok &= B4["above200"][kb]
    out = []
    for i in np.flatnonzero(ok):
        k = i - d["age"][i] - 1
        if k < 0 or np.sign(e21[k] - e200[k]) != -1 or d["age"][k] + 1 < 120: continue
        out.append(i)
    return np.array(out, np.int64)

def coin_job(args):
    sym, T0s, crash_ts = args
    B4 = _G["b4"]; d = prep(sym)
    if d is None: return [], [], [], [], []
    t, o, h, l, c, atr = d["t"], d["o"], d["h"], d["l"], d["c"], d["atr"]
    sL, sS, vr = bar_scores(d, B4)
    green, red = c > o, c < o
    h1 = E.load_h1(sym); h1i = dict(zip(h1.t.to_numpy(np.int64), range(len(h1))))
    h4 = E.h4_of(h1); t4 = h4.t.to_numpy(np.int64)
    dl = demo_long_signals(d, B4)
    ss = E.short_signals(d)[0]; ssi = np.array([x[0] for x in ss], np.int64)
    kbS = np.maximum(E.last_closed(B4["t"], t + M5, 4 * H), 0)
    sig, base, crash, have, ups = [], [], [], [], []
    for T0 in T0s:
        a, b = np.searchsorted(t, [T0 - 6 * H, T0 + 16 * H])
        if b - a < (22 * 12) * 0.9: continue
        have.append((sym, T0))
        w0, w1 = np.searchsorted(t, [T0, T0 + 16 * H])          # bar i dengan close dalam (T0, T0+16H]
        for side, sc, col in ((1, sL, green), (-1, sS, red)):
            sp = speed_pts(t, o, h, l, T0 - H, side)
            tot = sc[w0:w1] + sp
            for Sthr in (6, 8):
                for i in w0 + np.flatnonzero((tot >= Sthr) & col[w0:w1]):
                    if i < 250: continue
                    sl = sl_b0(d, i, side); dist = (c[i] - sl) / c[i] * side
                    if not (0.003 <= dist <= 0.08): continue
                    r0, x0, y0 = exit_sim(t, o, h, l, c, atr, i, c[i], sl, side, 0)
                    r1, x1, y1 = exit_sim(t, o, h, l, c, atr, i, c[i], sl, side, 1)
                    r2, x2, y2 = exit_sim(t, o, h, l, c, atr, i, c[i], sl, side, 2)
                    sig.append((sym, T0, side, Sthr, int(t[i] + M5), int(sc[i] + sp), float(vr[i]), r0, int(x0), y0, r1, int(x1), y1, r2, int(x2), y2, dist))
                    break
        # baseline demo #1: long T0+S1 (kandidat naik >=2%, RSI4H<80), short T1+S0 (BTC bear)
        k = h1i.get(T0 - H)
        if k is not None and h1.o.iat[k] > 0:
            j4 = E.last_closed(t4, T0 - H, 4 * H); r4 = h4.rsi.iat[j4] if j4 >= 0 else 50
            up = (h1.h.iat[k] - h1.o.iat[k]) / h1.o.iat[k] >= 0.02 and r4 < 80
            if up: ups.append((sym, T0))
            k0, k1 = np.searchsorted(dl, [w0, w1])
            for i in dl[k0:k1]:
                sl = min(l[i - 11:i + 1].min(), d["e200"][i]) * 0.998; dist = (c[i] - sl) / c[i]
                if not (0.003 <= dist <= 0.08): continue
                r = E.exit_sim(d, i, "close", c[i], sl, 1, 0); rb, xb, _ = exit_sim(t, o, h, l, c, atr, i, c[i], sl, 1, 2, 72)
                base.append((sym, T0, 1, int(up), int(t[i] + M5), r["R"], int(r["exit_t"]), r["why"], rb, int(xb), r["mfe"] - FEE2 / (dist + FEE2))); break
            k0, k1 = np.searchsorted(ssi, [w0, w1])
            for i in ssi[k0:k1]:
                if B4["above200"][kbS[i]]: continue
                sl = sl_b0(d, i, -1); dist = (sl - c[i]) / c[i]
                if not (0.003 <= dist <= 0.08): continue
                r = E.exit_sim(d, i, "close", c[i], sl, -1, 0); rb, xb, _ = exit_sim(t, o, h, l, c, atr, i, c[i], sl, -1, 2, 72)
                base.append((sym, T0, -1, -1, int(t[i] + M5), r["R"], int(r["exit_t"]), r["why"], rb, int(xb), r["mfe"] - FEE2 / (dist + FEE2))); break
    for tau in crash_ts:
        i = int(np.searchsorted(t, tau - M5))
        if i >= len(t) or t[i] != tau - M5 or i < 250: continue
        sp = speed_pts(t, o, h, l, tau - H, -1)
        sl = sl_b0(d, i, -1); dist = (sl - c[i]) / c[i]
        if not (0.003 <= dist <= 0.08): continue
        r0, x0, y0 = exit_sim(t, o, h, l, c, atr, i, c[i], sl, -1, 0)
        r1, x1, y1 = exit_sim(t, o, h, l, c, atr, i, c[i], sl, -1, 1)
        r2, x2, y2 = exit_sim(t, o, h, l, c, atr, i, c[i], sl, -1, 2)
        crash.append((sym, int(tau), int(sS[i] + sp), float(vr[i]), r0, int(x0), y0, r1, int(x1), y1, r2, int(x2), y2, dist))
    return sig, base, crash, have, ups

_G = {}
def _init():
    _G["b4"] = btc4(); _G["btc4_lab"] = E.h4_of(E.load_h1("BTCUSDT")); _G["br"] = E.breadth_table()

# ------------------------------------------------------------------ deteksi hari crash
def liquid50():
    """{hari: [50 koin]} sama dengan breadth Batch 1 (kuote 1H 30 hari sebelum hari itu, >=200 bar 4H)."""
    liq, c1 = {}, {}
    for sym in E.universe():
        h1 = E.load_h1(sym)
        if h1 is None or len(h1) < 900: continue
        h4 = E.h4_of(h1); dq = h1.assign(d=(h1.t // D) * D).groupby("d").q.sum()
        s = dq.rolling(30, min_periods=30).sum().shift(1)
        liq[sym] = s.where(pd.Series(h4.t.searchsorted(s.index) >= 200, index=s.index))
        c1[sym] = pd.Series(h1.c.to_numpy(float), index=h1.t.to_numpy(np.int64) + H)   # indeks = waktu close
    L = pd.DataFrame(liq).sort_index(); C = pd.DataFrame(c1).sort_index()
    top = {int(d0): list(L.loc[d0].dropna().nlargest(50).index) for d0 in L.index}
    return top, C

def crash_triggers():
    top, C = liquid50(); days = all_days(); ret = C / C.shift(4) - 1        # 4 jam (baris 1H kontinu)
    ret = ret[C.index.to_series().diff().fillna(H).eq(H)]
    trig, last = [], -10 ** 18
    for tau in ret.index:
        d0 = int((tau - 1) // D * D)
        if d0 not in days or d0 not in top: continue
        v = ret.loc[tau, top[d0]].dropna()
        if len(v) < 40: continue
        share = float((v <= -0.05).mean())
        if share >= 0.30 and tau >= last + 24 * H:
            trig.append({"tau": int(tau), "share": round(share, 3), "koin": top[d0],
                         "drop": {s: float(x) for s, x in v.items()}}); last = tau
    return trig

def build_signals():
    trig = crash_triggers(); days = all_days()
    per_coin = {}
    for tr in trig:
        for s in tr["koin"]: per_coin.setdefault(s, []).append(tr["tau"])
    elig = {}
    for per in BLOCKS:
        for T0, x in E.lists(per).items(): elig[int(T0)] = x["elig"]
    coins = {}
    for T0, ss in elig.items():
        for s in ss: coins.setdefault(s, []).append(T0)
    jobs = [(s, sorted(v), sorted(per_coin.get(s, []))) for s, v in coins.items()]
    sig, base, crash, have, ups = [], [], [], [], []
    with ProcessPoolExecutor(4, initializer=_init) as ex:
        for k, (a, b, c, hv, up) in enumerate(ex.map(coin_job, jobs, chunksize=2)):
            sig += a; base += b; crash += c; have += hv; ups += up
            if k % 50 == 0: print("koin", k, "/", len(jobs), "sinyal", len(sig), flush=True)
    XC = ["R0", "x0", "y0", "R1", "x1", "y1", "R2", "x2", "y2"]
    sig = pd.DataFrame(sig, columns=["sym", "T0", "side", "S", "ts", "score", "vr", *XC, "dist"])
    base = pd.DataFrame(base, columns=["sym", "T0", "side", "up", "ts", "R", "xt", "why", "R_lock", "xt_lock", "mfe"])
    crash = pd.DataFrame(crash, columns=["sym", "tau", "score", "vr", *XC, "dist"])
    sig.to_pickle(SIG_P); base.to_pickle(BASE_P); crash.to_pickle(CRASH_P)
    pd.to_pickle({"have": set(have), "ups": set(ups)}, os.path.join(LAB, "b3_have.pkl"))
    json.dump([{k: v for k, v in tr.items() if k != "koin"} for tr in trig], open(os.path.join(LAB, "b3_crash_trig.json"), "w"))
    print("SELESAI sinyal", len(sig), "baseline", len(base), "crash", len(crash), "pemicu crash", len(trig))

# ------------------------------------------------------------------ himpunan kandidat & kontrol
def day_sets():
    """{T0: (kand_long, kand_short, elig)} dengan elig dibatasi koin-hari yang lolos cek data (punya baris di tabel sinyal/peta 'have')."""
    out = {}
    for per in BLOCKS:
        for T0, x in E.lists(per).items(): out[int(T0)] = (x["K0"], x["short"], x["elig"])
    return out

def control_sets(sets, seed, have):
    rng = np.random.default_rng(seed * 1000 + 30); out = {}
    for T0 in sorted(sets):
        kl, ks, el = sets[T0]; pool = sorted(set(s for s in el if (s, T0) in have))
        cl = [s for s in kl if (s, T0) in have]; cs = [s for s in ks if (s, T0) in have]
        pl = sorted(set(pool) - set(cl)); ps = sorted(set(pool) - set(cs))
        rl = list(rng.choice(pl, min(len(cl), len(pl)), replace=False)) if pl else []
        rs = list(rng.choice(ps, min(len(cs), len(ps)), replace=False)) if ps else []
        out[T0] = (rl, rs)
    return out

# ------------------------------------------------------------------ portofolio
def portfolio(cands, cap=CAP):
    """cands: DataFrame ts, score, vr, sym, T0, side, R, xt. Kronologis, skor tertinggi dulu, maks cap posisi."""
    if not len(cands): return cands
    c = cands.sort_values(["ts", "score", "vr", "sym"], ascending=[True, False, False, True])
    take, opn, used = [], [], set()
    for r in c.itertuples(index=False):
        opn = [x for x in opn if x > r.ts]
        if (r.sym, r.T0) in used or (cap and len(opn) >= cap): continue
        take.append(r); opn.append(r.xt); used.add((r.sym, r.T0))
    return pd.DataFrame(take, columns=c.columns)

def version_trades(sig, sets_lr, arah, Sthr, X, btc_gate):
    """sets_lr: {T0: (long_list, short_list)}."""
    keyL = {(s, T0) for T0, (a, _) in sets_lr.items() for s in a}; keyS = {(s, T0) for T0, (_, b) in sets_lr.items() for s in b}
    g = sig[sig.S == Sthr]
    k = pd.Series(list(zip(g.sym, g.T0)), index=g.index)
    m = pd.Series(False, index=g.index)
    if "L" in arah: m |= (g.side == 1) & k.isin(keyL)
    if "S" in arah: m |= (g.side == -1) & k.isin(keyS)
    g = g[m]
    if arah == "LS":
        bull = btc_gate(g.ts.to_numpy()); g = g[np.where(g.side == 1, bull, ~bull)]
    g = g.assign(R=g[f"R{X}"], xt=g[f"x{X}"])[["ts", "score", "vr", "sym", "T0", "side", "R", "xt"]]
    return portfolio(g)

# ------------------------------------------------------------------ statistik & kriteria
def wib(ts): return pd.to_datetime(np.asarray(ts) + WIB, unit="ms")

def stats(g):
    if not len(g): return dict(n=0)
    g = g.sort_values(["ts", "sym"]); r = g.R.to_numpy(float); eq = np.r_[0, np.cumsum(r)]
    w, lo = r[r > 0], r[r <= 0]; tot = float(r.sum()); dt = wib(g.ts)
    day = g.groupby(dt.strftime("%Y-%m-%d").to_numpy()).R.sum(); mon = g.groupby(dt.strftime("%Y-%m").to_numpy()).R.sum()
    q = g.groupby(dt.to_period("Q").astype(str).to_numpy()).R.agg(["count", "sum"])
    qe = q[q["count"] >= PASS["q_min_n"]]
    return dict(n=int(len(r)), win=round(100 * len(w) / len(r), 1), exp=round(float(r.mean()), 3), total=round(tot, 1),
                PF=round(float(w.sum() / -lo.sum()), 2) if lo.sum() < 0 else 99.0,
                maxDD=round(float((np.maximum.accumulate(eq) - eq).max()), 1),
                hari_maks=round(float(day.max() / tot), 3) if tot > 0 else None,
                bulan_maks=round(float(mon.max() / tot), 3) if tot > 0 else None,
                kuartal_dihitung=int(len(qe)), kuartal_positif=int((qe["sum"] > 0).sum()),
                porsi_kuartal_positif=round(float((qe["sum"] > 0).mean()), 3) if len(qe) else 0.0)

def checks(s):
    ck = {"n>=100": s.get("n", 0) >= PASS["n"], "exp>=+0.15": (s.get("exp") or -9) >= PASS["exp"],
          "PF>=1.3": (s.get("PF") or 0) >= PASS["PF"],
          "kontrol>=+0.15": (s.get("selisih") if s.get("selisih") is not None else -9) >= PASS["beat"],
          "maxDD<=25": (s.get("maxDD") if s.get("maxDD") is not None else 99) <= PASS["maxDD"],
          "kuartal>=60%": s.get("porsi_kuartal_positif", 0) >= PASS["q_pos"],
          "hari<=15%": s.get("hari_maks") is not None and s["hari_maks"] <= PASS["day"],
          "bulan<=40%": s.get("bulan_maks") is not None and s["bulan_maks"] <= PASS["month"]}
    return ck, all(ck.values())

def per_quarter(g):
    if not len(g): return []
    dt = wib(g.ts); q = g.groupby(dt.to_period("Q").astype(str).to_numpy()).R.agg(trade="count", exp="mean", total="sum").reset_index()
    q.columns = ["kuartal", "trade", "exp", "total"]; q["exp"] = q.exp.round(3); q["total"] = q.total.round(1)
    return q.to_dict("records")

def per_month(g):
    if not len(g): return []
    dt = wib(g.ts); m = g.groupby(dt.strftime("%Y-%m").to_numpy()).R.agg(trade="count", exp="mean", total="sum").reset_index()
    m.columns = ["bulan", "trade", "exp", "total"]; m["exp"] = m.exp.round(3); m["total"] = m.total.round(1)
    return m.to_dict("records")

def with_ctrl(s, ctl):
    c = stats(ctl); s = dict(s); s["ktrl_n"], s["ktrl_exp"] = c.get("n", 0), c.get("exp")
    s["selisih"] = round(s["exp"] - c["exp"], 3) if s.get("n") and c.get("n") else None
    return s

# ------------------------------------------------------------------ penjaga & perintah
def guard():
    pre = os.path.join(HERE, "PREREG_batch3.md")
    if "STATUS: DIKUNCI" not in open(pre).read(): sys.exit("PREREG_batch3.md belum DIKUNCI.")
    files = [pre, "lab_b3.py", "lab_engine.py", "lab_select.py"]
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *files], cwd=HERE).returncode: sys.exit("berkas berbeda dari HEAD: commit dulu.")
    if os.path.exists(OUT): sys.exit(f"{OUT} sudah ada: Batch 3 hanya boleh dijalankan SEKALI.")
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()

XN = {0: "ATR", 1: "TP2R", 2: "LOCK"}
VERSIONS = [(a, s, x) for a in ("L", "S", "LS") for s in (6, 8) for x in (0, 1, 2)]
def vname(a, s, x): return f"{a}-S{s}-{XN[x]}"

def main_uji():
    head = guard()
    sig, base, crash = pd.read_pickle(SIG_P), pd.read_pickle(BASE_P), pd.read_pickle(CRASH_P)
    trig = json.load(open(os.path.join(LAB, "b3_crash_trig.json")))
    B4 = btc4(); gate = lambda ts: B4["above200"][np.maximum(E.last_closed(B4["t"], ts, 4 * H), 0)]
    sets = day_sets(); hv = pd.read_pickle(os.path.join(LAB, "b3_have.pkl")); have, ups = hv["have"], hv["ups"]
    cand = {T0: ([s for s in a if (s, T0) in have], [s for s in b if (s, T0) in have]) for T0, (a, b, _) in sets.items()}
    ctrls = [control_sets(sets, sd, have) for sd in SEEDS]
    res = {"commit": head, "versi": [], "walk_forward": {}, "baseline": {}, "crash": {}}
    trades = {}
    for a, s, x in VERSIONS:
        tv = version_trades(sig, cand, a, s, x, gate)
        tc = [version_trades(sig, cs, a, s, x, gate) for cs in ctrls]
        for side, lab in ((1, "long"), (-1, "short")):
            if (side == 1 and a == "S") or (side == -1 and a == "L"): continue
            g = tv[tv.side == side]; ctl = pd.concat([z[z.side == side] for z in tc], ignore_index=True)
            st = with_ctrl(stats(g), ctl); ck, ok = checks(st)
            res["versi"].append({"versi": vname(a, s, x), "arah_trade": lab, **st, "cek": ck, "LOLOS": ok,
                                 "kuartal": per_quarter(g), "bulanan": per_month(g)})
            trades[(vname(a, s, x), lab)] = g
    # walk-forward deskriptif
    qs = sorted({q for g in trades.values() if len(g) for q in wib(g.ts).to_period("Q").astype(str)})
    for lab in ("long", "short"):
        keys = [k for k in trades if k[1] == lab]; picked = []
        for qi, q in enumerate(qs[1:], 1):
            best, bv = None, -9
            for k in keys:
                g = trades[k]; gq = wib(g.ts).to_period("Q").astype(str)
                past = g[gq.isin(qs[:qi])]
                if len(past) >= 30 and past.R.mean() > bv: best, bv = k, past.R.mean()
            if best is None: continue
            g = trades[best]; cur = g[wib(g.ts).to_period("Q").astype(str) == q]
            picked.append({"kuartal": q, "versi": best[0], "exp_lalu": round(float(bv), 3), "trade": len(cur),
                           "exp": round(float(cur.R.mean()), 3) if len(cur) else None, "total": round(float(cur.R.sum()), 1)})
        allp = pd.concat([trades[(p["versi"], lab)][wib(trades[(p["versi"], lab)].ts).to_period("Q").astype(str) == p["kuartal"]] for p in picked], ignore_index=True) if picked else pd.DataFrame(columns=["ts", "sym", "R"])
        res["walk_forward"][lab] = {"pilihan": picked, **stats(allp)}
    # baseline demo #1
    for side, lab in ((1, "long"), (-1, "short")):
        b = base[base.side == side]
        if side == 1: b = b[[k in ups for k in zip(b.sym, b.T0)]]
        else:
            keyS = {(s, T0) for T0, (_, z) in cand.items() for s in z}; b = b[[k in keyS for k in zip(b.sym, b.T0)]]
        b = b.assign(score=0, vr=0.0, xt=b.xt)
        ctl = []
        for sd, cs in zip(SEEDS, ctrls):
            bb = base[base.side == side]
            if side == 1:          # kandidat demo long = naik >=2% di bar 06.00; kontrol dari eligible lain, jumlah sama
                rng = np.random.default_rng(sd * 1000 + 50); key = set()
                for T0 in sorted(sets):
                    el = sorted(s for s in sets[T0][2] if (s, T0) in have); up = [s for s in el if (s, T0) in ups]
                    pool = sorted(set(el) - set(up))
                    if pool and up: key |= {(s, T0) for s in rng.choice(pool, min(len(up), len(pool)), replace=False)}
            else: key = {(s, T0) for T0, z in cs.items() for s in z[1]}
            ctl.append(bb[[k in key for k in zip(bb.sym, bb.T0)]])
        ctl = pd.concat(ctl, ignore_index=True)
        for nm, rc, xc, aturan in (("A", "R", "xt", "demo #1 apa adanya (X1 v3, 72 jam)"), ("B", "R_lock", "xt_lock", "demo #1 + stepped lock (72 jam)")):
            bb_ = b.assign(R=b[rc], xt=b[xc]); cc_ = ctl.assign(R=ctl[rc], xt=ctl[xc])
            st = with_ctrl(stats(bb_), cc_); ck, ok = checks(st)
            b3 = portfolio(bb_[["ts", "score", "vr", "sym", "T0", "side", "R", "xt"]])
            res["baseline"][f"{nm}-{lab}"] = {"aturan": aturan, **st, "cek": ck, "LOLOS": ok, "kuartal": per_quarter(bb_),
                                              "bulanan": per_month(bb_), "batas_3_posisi": stats(b3)}
        grp = pd.cut(b.mfe, [-99, 1, 2, 3, 99], right=False, labels=["<1R", "1-2R", "2-3R", ">=3R"])
        mt = b.groupby(grp, observed=False).agg(trade=("R", "size"), mfe_rata=("mfe", "mean"), R_A=("R", "mean"), R_B=("R_lock", "mean"),
                                                total_A=("R", "sum"), total_B=("R_lock", "sum")).round(3).reset_index()
        big = b[b.mfe >= 2]
        res["baseline"][f"MFE-{lab}"] = {"trade": int(len(b)), "mfe_ge_2R": int(len(big)),
                                         "mfe_rata_ge2": round(float(big.mfe.mean()), 2) if len(big) else None,
                                         "R_A_rata_ge2": round(float(big.R.mean()), 2) if len(big) else None,
                                         "R_B_rata_ge2": round(float(big.R_lock.mean()), 2) if len(big) else None,
                                         "kelompok": mt.astype({"mfe": str}).rename(columns={"mfe": "kelompok_mfe"}).to_dict("records")}
    # modul crash
    rng_rows = {tr["tau"]: tr for tr in trig}
    for X in (0, 1, 2):
        pick, ctl = [], []
        for tau, tr in rng_rows.items():
            g = crash[crash.tau == tau]
            if not len(g): continue
            g = g.assign(drop=g.sym.map(tr["drop"]).fillna(0)).sort_values(["score", "drop", "sym"], ascending=[False, True, True])
            pick.append(g.head(3))
            for sd in SEEDS:
                rng = np.random.default_rng(sd * 1000 + 40 + int(tau // H) % 997)
                ctl.append(g.iloc[rng.choice(len(g), min(3, len(g)), replace=False)])
        def fmt(z): return z.assign(ts=z.tau, R=z[f"R{X}"], xt=z[f"x{X}"]) if len(z) else pd.DataFrame(columns=["ts", "sym", "R"])
        P = fmt(pd.concat(pick, ignore_index=True) if pick else pd.DataFrame()); Cc = fmt(pd.concat(ctl, ignore_index=True) if ctl else pd.DataFrame())
        st = with_ctrl(stats(P), Cc); ck, ok = checks(st)
        res["crash"][f"crash-{XN[X]}"] = {**st, "cek": ck, "LOLOS": ok, "pemicu": len(trig),
                                                                 "bulanan": per_month(P), "trade": P[["sym", "ts", "R"]].assign(ts=lambda z: wib(z.ts).astype(str)).to_dict("records") if len(P) else []}
    res["pemicu_crash"] = [{"waktu_wib": str(wib([tr["tau"]])[0]), "porsi_turun": tr["share"]} for tr in trig]
    json.dump(res, open(OUT, "w"), indent=1, default=str)
    pd.to_pickle(trades, os.path.join(LAB, "b3_trades.pkl"))
    for v in res["versi"]:
        print(v["versi"], v["arah_trade"], {k: v.get(k) for k in ("n", "exp", "PF", "maxDD", "selisih", "porsi_kuartal_positif", "hari_maks", "bulan_maks")}, "LOLOS" if v["LOLOS"] else "")
    print("baseline", {k: {a: v.get(a) for a in ("n", "exp", "PF", "maxDD", "selisih")} for k, v in res["baseline"].items()})
    print("crash", {k: {a: v.get(a) for a in ("n", "exp", "PF", "maxDD", "selisih")} for k, v in res["crash"].items()})
    print("walk-forward", {k: {a: v.get(a) for a in ("n", "exp", "PF")} for k, v in res["walk_forward"].items()})

def main_cek():
    """Mekanik saja: jumlah sinyal dan sebaran skor, tanpa R."""
    sig, base, crash = pd.read_pickle(SIG_P), pd.read_pickle(BASE_P), pd.read_pickle(CRASH_P)
    trig = json.load(open(os.path.join(LAB, "b3_crash_trig.json")))
    print("sinyal", len(sig), "koin-hari", sig[["sym", "T0"]].drop_duplicates().shape[0])
    print(sig.groupby(["side", "S"]).size().to_string())
    print("skor:", sig.groupby("S").score.describe()[["min", "50%", "max"]].to_string())
    print("entry dalam jendela:", bool(((sig.ts > sig.T0) & (sig.ts <= sig.T0 + 16 * H)).all()), "exit>=entry:", bool(((sig.x0 >= sig.ts) & (sig.x1 >= sig.ts) & (sig.x2 >= sig.ts)).all()),
          "hold<=48j:", bool((sig[["x0", "x1", "x2"]].max(axis=1) - sig.ts <= 48 * H + M5).all()), "baseline lock hold<=72j:", bool((base.xt_lock - base.ts <= 72 * H + M5).all()))
    print("dist:", round(float(sig.dist.min()), 4), round(float(sig.dist.max()), 4))
    print("baseline sinyal", base.groupby("side").size().to_dict(), "long naik>=2%", int(base[base.side == 1].up.sum()))
    print("pemicu crash", len(trig), [str(wib([t["tau"]])[0])[:13] for t in trig])
    print("baris crash", len(crash), "per pemicu", crash.groupby("tau").size().describe()[["min", "50%", "max"]].to_dict())

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sinyal": build_signals()
    elif cmd == "cek": main_cek()
    elif cmd == "uji": main_uji()

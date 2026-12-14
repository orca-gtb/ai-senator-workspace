"""v8: Dual Squeeze LONG (metode long Nanda sendiri) di semua koin. Lihat PREREG_v8_dual_squeeze.md.

  python3 v8_dual_squeeze.py count <tag> [<tag> ...]  # HANYA hitung sinyal di blok lama (tanpa R) untuk estimasi n
  python3 v8_dual_squeeze.py fetch                    # unduh blok uji v8 (±15 Sep - 24 Nov 2025): 1H, 1D, 5m per kandidat
  python3 v8_dual_squeeze.py test                     # vonis H1 & H2 di blok v8, SEKALI (dijalankan 14 Des 2026, lihat RESULTS_v8.md)

Semua TF dihitung dari bar yang SUDAH selesai saat close bar 15m pemicu (tanpa lookahead).
"""
import os, sys, json, random, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "explore"))
from bitget import DATA, cached, symbols
from v1 import FEE, SLIP
from ind import ema, rsi, atr, resample
from v1_report import stats

H, D, M5, M15 = 3_600_000, 86_400_000, 300_000, 900_000
# ---- ambang (dikunci di PREREG_v8_dual_squeeze.md; JANGAN diubah setelah melihat hasil blok v8) ----
TOP_N = 20            # kandidat = 20 koin 24h% tertinggi (24h% > 0) pada 07:00 WIB
MON_H = 48            # dipantau hari itu + hari berikutnya
GAP = 0.015           # jarak (EMA21 - EMA200) / harga <= 1.5% di 15m (V3: 1H tanpa syarat jarak)
BB_P, BB_N = 40, 96   # persentil lebar BB(21, 1.5) 15m <= 40 dari 96 bar (24 jam) sebelumnya
RSI_LO, RSI_HI = 50.0, 65.0   # V3 (pilihan Nanda 14 Des 2026); draf awal 55-60 = 0 sinyal di blok lama
VOL_X = 2.0           # pemicu: volume >= 2x rata-rata 20 bar 15m sebelumnya
SWING = 12            # swing low = low terendah 12 bar 15m (3 jam) terakhir
TRAIL_AT, PIVOT, MAXH = 1.5, 3, 72   # exit X1 di data 5m
DAYS_TEST = None      # diisi dari meta saat test
V8_END = 1764374400000            # 29 Nov 2025 00:00 UTC = awal blok v4 (blok v8 = 110 hari sebelumnya)
V8_START = V8_END - 110 * D
V8_LAST_T = V8_END - 5 * D        # kandidat terakhir 24 Nov 2025: exit (maks 48+72 jam) tidak masuk blok v4

def rwa_set(): return set(json.load(open(os.path.join(DATA, "rwa.json"))))

# ---------------- data ----------------
def meta(tag):
    if tag == "v8": return json.load(open(os.path.join(DATA, "meta_v8.json")))
    return json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))

def h1(sym, tag):
    m = meta(tag); p = os.path.join(DATA, f"{sym}_1H_{m['start']}_{m['end']}.pkl")
    return pd.read_pickle(p) if os.path.exists(p) else None

def universe(tag):
    m = meta(tag); rwa = rwa_set(); out = []
    for s in m["symbols"]:
        x = h1(s["symbol"], tag)
        if s["symbol"] not in rwa and x is not None and len(x) >= 900: out.append(s["symbol"])
    return out

def days(tag):
    m = meta(tag); first = m["end"] - 75 * D - H          # T = 23:00 UTC (06:00 WIB), sama dengan semua uji sebelumnya
    last = V8_LAST_T - H if tag == "v8" else m["end"] - H
    return list(range(first, last + 1, D))

def candidates(tag, seed=7):
    """Per hari: TOP_N 24h% tertinggi (24h% > 0) + kontrol acak (koin non-kandidat, jumlah sama)."""
    syms = universe(tag); px = {}
    for s in syms:
        x = h1(s, tag); px[s] = dict(zip(x.t.to_numpy(), x.c.to_numpy()))
    rng = random.Random(seed); cand, ctrl = [], []
    for T in days(tag):
        ch = {}
        for s in syms:
            a, b = px[s].get(T), px[s].get(T - 24 * H)
            if a and b and (T - 35 * D) in px[s]: ch[s] = a / b - 1      # umur >= 35 hari
        top = [s for s, v in sorted(ch.items(), key=lambda kv: -kv[1]) if v > 0][:TOP_N]
        rest = sorted(set(ch) - set(top))
        cand += [{"sym": s, "T": T, "ch24": round(ch[s], 4)} for s in top]
        ctrl += [{"sym": s, "T": T, "ch24": round(ch[s], 4)} for s in rng.sample(rest, min(len(top), len(rest)))]
    return cand, ctrl

def m5_window(sym, tag, T):
    """5m [T-84j, T+MON_H+MAXH+2j). Blok lama: dari m5store (kontinu). Blok v8: unduh per kandidat (cache)."""
    a, b = T - 84 * H, T + (MON_H + MAXH + 2) * H
    if tag == "v8": return cached(sym, "5m", a, b)
    import m5store
    m5 = m5store.load(sym, tag)
    if m5 is None: return None
    return m5[(m5.t >= a) & (m5.t < b)].reset_index(drop=True)

def daily_candles(sym, start_ms, end_ms):
    """1D Bitget (batas 90 bar per panggilan, jadi tidak lewat bitget.candles yang menganggap 200)."""
    from bitget import _get, PT
    out = {}; end = end_ms
    while end > start_ms:
        d = _get("history-candles", {"symbol": sym, "productType": PT, "granularity": "1D", "endTime": end, "limit": 90})
        if not d: break
        for r in d: out[int(r[0])] = [float(x) for x in r[1:7]]
        first = min(int(r[0]) for r in d)
        if first >= end or len(d) < 90: break
        end = first
    rows = [[t] + v for t, v in sorted(out.items()) if start_ms <= t < end_ms]
    return pd.DataFrame(rows, columns=["t", "o", "h", "l", "c", "v", "q"])

def d1(sym):
    p = os.path.join(DATA, f"{sym}_1D_v8.pkl")
    return pd.read_pickle(p) if os.path.exists(p) else None

# ---------------- sinyal ----------------
def last_closed(t_bar, tf_ms, t_close):
    """indeks bar TF yang sudah selesai pada waktu t_close (bar mulai <= t_close - tf)."""
    return np.searchsorted(t_bar, t_close - tf_ms, side="right") - 1

def signal(sym, tag, T):
    """Pemicu pertama dalam jendela pantau -> dict entry (atau alasan gugur)."""
    w = m5_window(sym, tag, T); x1 = h1(sym, tag)
    if w is None or len(w) < 1200 or x1 is None: return {"st": "nodata"}
    m15 = resample(w, M15).reset_index(drop=True)
    t, o, h, l, c, q = (m15[k].to_numpy(dtype=float) for k in "tohlcq")
    e21, e200, r15, a15 = ema(c, 21), ema(c, 200), rsi(c), atr(h, l, c)
    cs = pd.Series(c); mid, sd = cs.rolling(21).mean(), cs.rolling(21).std(ddof=0)
    bbr = pd.Series((3 * sd / mid).to_numpy()).rolling(BB_N).rank(pct=True).to_numpy() * 100
    vr = (pd.Series(q) / pd.Series(q).rolling(20).mean().shift(1)).to_numpy()
    # 1H & 4H dari data 1H 110 hari (EMA200 4H konvergen)
    th = x1.t.to_numpy(); ch = x1.c.to_numpy(dtype=float)
    h_e21, h_e200, h_rsi = ema(ch, 21), ema(ch, 200), rsi(ch)
    x4 = resample(x1, 4 * H).reset_index(drop=True); t4 = x4.t.to_numpy(); c4 = x4.c.to_numpy(dtype=float)
    f_e21, f_e200, f_rsi = ema(c4, 21), ema(c4, 200), rsi(c4)
    close_t = t + M15
    for i in range(300, len(t)):          # >= 300 bar 15m (75 jam) agar EMA200 & persentil BB terisi
        if close_t[i] <= T + H: continue
        if close_t[i] > T + (MON_H + 1) * H: break
        j = i - 1
        # 15m (bar sebelum pemicu): squeeze + RSI
        if not (e21[j] > e200[j] and (e21[j] - e200[j]) / c[j] <= GAP and bbr[j] <= BB_P and RSI_LO <= r15[j] <= RSI_HI): continue
        # pemicu 15m
        body = abs(c[i] - o[i])
        if not (c[i] > o[i] and c[i] > e21[i] and 0.2 * a15[i] <= body <= 1.0 * a15[i] and vr[i] >= VOL_X): continue
        k = last_closed(th, H, close_t[i])
        if k < 200 or not (h_e21[k] > h_e200[k] and RSI_LO <= h_rsi[k] <= RSI_HI): continue   # V3: tanpa syarat jarak 1H
        k4 = last_closed(t4, 4 * H, close_t[i])
        if k4 < 200 or not (f_e21[k4] > f_e200[k4] and RSI_LO <= f_rsi[k4] <= RSI_HI): continue
        sl = min(l[i - SWING + 1:i + 1].min(), e200[i]) * 0.998
        dist = (c[i] - sl) / c[i]
        if not (0.003 <= dist <= 0.08): continue
        return {"st": "sinyal", "i15": i, "entry_close_t": int(close_t[i]), "entry": float(c[i]), "sl": float(sl), "dist": dist, "w": w}
    return {"st": "none"}

def exit_x1(w, entry_close_t, entry, sl):
    """X1 di 5m: sama dengan v4_cap_exit.exit_v (long), SL awal diberikan dari aturan 15m."""
    t, o, h, l, c = (w[k].to_numpy(dtype=float) for k in "tohlc")
    i = int(np.searchsorted(t, entry_close_t - M5))          # bar 5m terakhir di dalam bar 15m pemicu
    dist = (entry - sl) / entry; N = 1 / (dist + 0.0012); ee = entry * (1 + SLIP); trail = False; mfe = 0.0
    for j in range(i + 1, len(t)):
        if t[j] >= t[i] + MAXH * H: xp, why, xt = c[j - 1], "hold72", t[j]; break
        if l[j] <= sl: xp = min(sl, o[j]); why = "sl+" if trail else "sl"; xt = t[j] + M5; break
        fav = h[j] / ee - 1; mfe = max(mfe, N * fav)
        if N * fav - N * FEE * 2 >= TRAIL_AT: trail = True
        if trail and j - PIVOT > i:
            k = j - PIVOT
            if l[k] == l[k - PIVOT:k + PIVOT + 1].min(): sl = max(sl, entry * 1.0022, l[k] * 0.998)
    else: xp, why, xt = c[-1], "data_habis", t[-1] + M5
    ret = xp * (1 - SLIP) / ee - 1
    return {"entry_t": int(entry_close_t), "exit_t": int(xt), "why": why, "R": N * ret - N * FEE * 2, "mfe": mfe}

def run(tag, grp_rows, with_exit):
    def one(job):
        grp, r = job
        s = signal(r["sym"], tag, r["T"])
        out = {"grp": grp, **r, "st": s["st"]}
        if s["st"] == "sinyal":
            out.update({k: s[k] for k in ("entry_close_t", "dist")})
            if with_exit: out.update(exit_x1(s["w"], s["entry_close_t"], s["entry"], s["sl"]))
        return out
    with ThreadPoolExecutor(8) as ex: return pd.DataFrame(list(ex.map(one, grp_rows)))

def dedupe(df):
    """Satu posisi aktif per simbol: sinyal baru diabaikan bila posisi simbol itu masih terbuka."""
    df = df[df.st == "sinyal"].sort_values("entry_t"); keep, busy = [], {}
    for idx, r in df.iterrows():
        if r.entry_t >= busy.get(r.sym, 0): keep.append(idx); busy[r.sym] = r.exit_t
    return df.loc[keep]

def daily_above(df):
    """H2: close 1D terakhir yang sudah selesai > EMA200 1D (candle 1D Bitget). NaN = riwayat < 200 hari."""
    res = []
    for _, r in df.iterrows():
        x = d1(r.sym)
        if x is None or len(x) < 200: res.append(np.nan); continue
        e = ema(x.c.to_numpy(dtype=float), 200); k = last_closed(x.t.to_numpy(), D, r.entry_t)
        res.append(float(x.c.iat[k] > e[k]) if k >= 199 else np.nan)
    return np.array(res)

def summ(g):
    if not len(g): return {"n": 0}
    s = stats(g.sort_values("entry_t").R); w = g.R[g.R > 0]; s["avg_win"] = round(float(w.mean()), 2) if len(w) else 0.0
    return s

def verdict(t, c):
    s, sc = summ(t), summ(c)
    if s["n"] < 30: return "BELUM CUKUP DATA", s, sc, {}
    ck = {"exp > 0": s["exp"] > 0, "exp > kontrol": s["exp"] > sc.get("exp", -9)}
    layak = {"exp > +0.10R": s["exp"] > 0.10, "PF >= 1.2": s["PF"] >= 1.2, "tanpa top-3 > 0": s["tanpa_top3"] > 0,
             "maxDD <= 20R": s["maxDD"] <= 20, "n >= 60": s["n"] >= 60}
    v = "LOLOS" if all(ck.values()) else "GAGAL"
    if v == "LOLOS" and all(layak.values()): v = "LOLOS + LAYAK DIPASANG"
    return v, s, sc, {**ck, **{"layak: " + k: x for k, x in layak.items()}}

# ---------------- perintah ----------------
def count(tags):
    """Estimasi n dari blok lama: hanya jumlah sinyal (tidak ada exit, tidak ada R)."""
    out = {}
    for tag in tags:
        cand, ctrl = candidates(tag)
        df = run(tag, [("kand", r) for r in cand] + [("kontrol", r) for r in ctrl], with_exit=False)
        out[tag] = {g: df[df.grp == g].st.value_counts().to_dict() for g in ("kand", "kontrol")}
        print(tag, out[tag], flush=True)
    json.dump(out, open(os.path.join(DATA, "v8_count_lama.json"), "w"), indent=1)

def fetch():
    """1H 110 hari + 1D (400 hari) semua simbol, lalu 5m per kandidat & kontrol. Resumable (cache per berkas)."""
    p = os.path.join(DATA, "meta_v8.json")
    if not os.path.exists(p):
        json.dump({"end": V8_END, "start": V8_START, "symbols": symbols()}, open(p, "w"))
    m = meta("v8"); done = [0]
    def base(s):
        try:
            cached(s["symbol"], "1H", V8_START, V8_END)
            q = os.path.join(DATA, f"{s['symbol']}_1D_v8.pkl")
            if not os.path.exists(q): daily_candles(s["symbol"], V8_END - 400 * D, V8_END).to_pickle(q)
        except Exception as e: print("ERR", s["symbol"], str(e)[:80], flush=True)
        done[0] += 1
        if done[0] % 100 == 0: print("1H/1D", done[0], flush=True)
    with ThreadPoolExecutor(12) as ex: list(ex.map(base, m["symbols"]))
    cand, ctrl = candidates("v8"); rows = cand + ctrl; done[0] = 0
    print("kandidat", len(cand), "kontrol", len(ctrl), flush=True)
    def m5(r):
        try: m5_window(r["sym"], "v8", r["T"])
        except Exception as e: print("ERR5", r["sym"], str(e)[:80], flush=True)
        done[0] += 1
        if done[0] % 200 == 0: print("5m", done[0], "/", len(rows), flush=True)
    with ThreadPoolExecutor(12) as ex: list(ex.map(m5, rows))
    print("SELESAI v8", flush=True)

def test():
    out = os.path.join(DATA, "v8_test.json")
    if os.path.exists(out): sys.exit("v8_test.json sudah ada: uji hanya boleh dijalankan SEKALI.")
    cand, ctrl = candidates("v8")
    df = run("v8", [("kand", r) for r in cand] + [("kontrol", r) for r in ctrl], with_exit=True)
    res = {"status_kandidat": {g: df[df.grp == g].st.value_counts().to_dict() for g in ("kand", "kontrol")}}
    tk, tc = dedupe(df[df.grp == "kand"]), dedupe(df[df.grp == "kontrol"])
    tk = tk.assign(d1up=daily_above(tk)); tc = tc.assign(d1up=daily_above(tc))
    for name, a, b in [("H1", tk, tc), ("H2", tk[tk.d1up == 1], tc[tc.d1up == 1])]:
        v, s, sc, ck = verdict(a, b); res[name] = {"vonis": v, "strategi": s, "kontrol": sc, "cek": ck}
    res["H2_tanpa_data_1D"] = {"kand": int(tk.d1up.isna().sum()), "kontrol": int(tc.d1up.isna().sum())}
    res["per_bulan"] = {k: summ(g) for k, g in tk.groupby(pd.to_datetime(tk.entry_t, unit="ms").dt.strftime("%Y-%m"))}
    res["per_24h"] = {k: summ(g) for k, g in tk.groupby(pd.cut(tk.ch24, [0, .05, .15, .30, 99]).astype(str))}
    tk.drop(columns=[c for c in ("w",) if c in tk]).to_pickle(os.path.join(DATA, "v8_trades.pkl"))
    print(json.dumps(res, indent=1, default=str)); json.dump(res, open(out, "w"), indent=1, default=str)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "count": count(sys.argv[2:] or ["v3", "oos", "fresh", "disc"])
    elif cmd == "fetch": fetch()
    elif cmd == "test": test()
    else: sys.exit(__doc__)

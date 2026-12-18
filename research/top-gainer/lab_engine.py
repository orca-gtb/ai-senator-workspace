"""Sebastian Lab Batch 1 — mesin backtest ARM 1 (LONG Top Gainer Hunter) dan ARM 2 (SHORT modul trade normal).
Aturan lengkap: PREREG_batch1.md. Data: lab_data.py (data/lab) + data/m5c (5m kontinu blok v4..disc).

  python3 lab_engine.py prep               # breadth top-50 + daftar K0 semua periode (untuk unduhan 1m K1)
  python3 lab_engine.py run <arm> <per>    # arm: long|short, per: disc|val|hold|bersih  -> data/lab/rows_<arm>_<per>.pkl
Periode val/hold/bersih hanya boleh dijalankan lewat lab_select.py (penjaga sekali-jalan).
"""
import os, sys, json, glob, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from bitget import DATA
from ind import ema, rsi, atr, resample

H, D, M5, M15 = 3_600_000, 86_400_000, 300_000, 900_000
FEE2, SLIP = 0.0012, 0.0005           # fee pulang-pergi 0.12%, slippage 0.05% per sisi
LAB = os.path.join(DATA, "lab"); M5C = os.path.join(DATA, "m5c")
MS = lambda s: int(pd.Timestamp(s, tz="UTC").value // 10**6)
PERIODS = {"bersih": ("2025-02-01", "2025-08-31"), "disc": ("2025-09-15", "2025-12-31"),
           "val": ("2026-01-01", "2026-02-12"), "hold": ("2026-02-13", "2026-11-30")}
M5C_TAGS = ["v4", "v3", "oos", "fresh", "disc"]

def days(per):
    a, b = PERIODS[per]; return list(range(MS(a), MS(b) + 1, D))   # T0 = 00:00 UTC = 07:00 WIB

def universe(): return [s["symbol"] for s in json.load(open(os.path.join(LAB, "universe.json")))]

def load_h1(sym):
    p = os.path.join(LAB, "h1", f"{sym}.pkl")
    return pd.read_pickle(p) if os.path.exists(p) else None

def load_m5(sym):
    parts = [os.path.join(LAB, "m5", f"{sym}_{s}.pkl") for s in ("bersih", "disc")] + \
            [os.path.join(M5C, f"{sym}_{t}.pkl") for t in M5C_TAGS]
    dfs = [pd.read_pickle(p) for p in parts if os.path.exists(p)]
    dfs = [d for d in dfs if len(d)]
    if not dfs: return None
    return pd.concat(dfs).drop_duplicates("t").sort_values("t").reset_index(drop=True)

# ---------------------------------------------------------------- global: BTC 4H, breadth, kandidat harian
def h4_of(h1):
    h4 = resample(h1, 4 * H).reset_index(drop=True)
    h4["e200"] = ema(h4.c.to_numpy(), 200); h4["rsi"] = rsi(h4.c.to_numpy()); h4["n"] = np.arange(len(h4))
    return h4

def last_closed(tb, ts, span):
    """Indeks bar (mulai tb, panjang span) terakhir yang sudah SELESAI pada waktu ts."""
    return np.searchsorted(tb, np.asarray(ts) - span, side="right") - 1

def breadth_table():
    """Per bar 4H: % dari 50 koin paling likuid (q 1H 30 hari sebelum T0 hari itu, >=200 bar 4H) yang close 4H > EMA200 4H."""
    p = os.path.join(LAB, "breadth.pkl")
    if os.path.exists(p): return pd.read_pickle(p)
    above, liq = {}, {}
    for sym in universe():
        h1 = load_h1(sym)
        if h1 is None or len(h1) < 900: continue
        h4 = h4_of(h1); ok = h4.n >= 200
        above[sym] = pd.Series(np.where(ok, (h4.c > h4.e200).astype(float), np.nan), index=h4.t)
        dq = h1.assign(d=(h1.t // D) * D).groupby("d").q.sum()
        liq[sym] = dq.rolling(30, min_periods=30).sum().shift(1)        # 30 hari penuh SEBELUM hari d
        liq[sym] = liq[sym].where(pd.Series(h4.t.searchsorted(liq[sym].index) >= 200, index=liq[sym].index))
    A = pd.DataFrame(above).sort_index(); L = pd.DataFrame(liq).sort_index()
    out = []
    for t in A.index:
        d0 = (t // D) * D
        if d0 not in L.index: continue
        top = L.loc[d0].dropna().nlargest(50).index
        v = A.loc[t, top].dropna()
        if len(v) >= 40: out.append((t, float(v.mean())))
    b = pd.DataFrame(out, columns=["t", "breadth"]); b.to_pickle(p); return b

def daily_lists(per):
    """K0, K2 (long) dan kandidat short per hari + kelayakan umur. Dari 1H bursa."""
    T0s = days(per); out = {T0: {"elig": [], "g24": {}, "g06": {}, "short": []} for T0 in T0s}
    for sym in universe():
        h1 = load_h1(sym)
        if h1 is None or not len(h1): continue
        idx = dict(zip(h1.t.to_numpy(), range(len(h1)))); first = h1.t.iat[0]
        h4 = h4_of(h1); t4 = h4.t.to_numpy()
        for T0 in T0s:
            if first > T0 - 35 * D: continue
            k = idx.get(T0 - H); k24 = idx.get(T0 - 25 * H)
            if k is None or k24 is None: continue
            b = h1.iloc[k]; out[T0]["elig"].append(sym)
            if h1.c.iat[k24] > 0: out[T0]["g24"][sym] = b.c / h1.c.iat[k24] - 1
            if b.o > 0:
                out[T0]["g06"][sym] = b.c / b.o - 1
                j = last_closed(t4, T0 - H, 4 * H); r4 = h4.rsi.iat[j] if j >= 0 else 50
                if (b.o - b.l) / b.o >= 0.02 and r4 > 20: out[T0]["short"].append(sym)
    for T0, x in out.items():
        x["K0"] = sorted(x["g24"], key=lambda s: -x["g24"][s])[:20]
        x["K2"] = sorted(x["g06"], key=lambda s: -x["g06"][s])[:10]
    return out

def k1_from_m1(sym, T0):
    """K1: di bar 1H 06:00 WIB, dari +1% ke +2% (high vs open bar) dalam <=15 menit, data 1m."""
    p = os.path.join(LAB, "m1", f"{sym}_{T0}.pkl")
    if not os.path.exists(p): return None
    m = pd.read_pickle(p)
    if len(m) < 50: return None
    o0 = m.o.iat[0]; h = m.h.to_numpy(); t = m.t.to_numpy()
    a = np.flatnonzero(h >= o0 * 1.01); b = np.flatnonzero(h >= o0 * 1.02)
    return bool(len(a) and len(b) and t[b[0]] - t[a[0]] <= 15 * 60_000)

def lists(per):
    p = os.path.join(LAB, f"lists_{per}.json")
    if os.path.exists(p): return {int(k): v for k, v in json.load(open(p)).items()}
    L = daily_lists(per)
    for T0, x in L.items():
        x["K1"] = [s for s in x["K0"] if k1_from_m1(s, T0)]
        x["K1_missing"] = sum(k1_from_m1(s, T0) is None for s in x["K0"])
        del x["g24"], x["g06"]
    json.dump(L, open(p, "w")); return L

# ---------------------------------------------------------------- per koin: indikator + sinyal entry
def series(sym, per, btc4, br):
    a, b = PERIODS[per]; lo, hi = MS(a) - 6 * D, MS(b) + 5 * D
    m5 = load_m5(sym); h1 = load_h1(sym)
    if m5 is None or h1 is None: return None
    m5 = m5[(m5.t >= lo) & (m5.t < hi)].reset_index(drop=True)
    if len(m5) < 600: return None
    t, o, h, l, c, q = (m5[k].to_numpy(dtype=float) for k in "tohlcq"); t = t.astype(np.int64)
    d = dict(t=t, o=o, h=h, l=l, c=c, e21=ema(c, 21), e200=ema(c, 200), atr=atr(h, l, c))
    qs = pd.Series(q); d["vr"] = (qs / qs.rolling(20).mean().shift(1)).to_numpy()
    d["body"] = np.abs(c - o)
    # 15m BB(21,1.5) squeeze: lebar = 3*sd/mid, persentil 96 bar 15m (24 jam)
    m15 = resample(m5, M15).reset_index(drop=True); c15 = m15.c.astype(float)
    sd = c15.rolling(21).std(ddof=0); mid = c15.rolling(21).mean()
    w15 = pd.Series((3 * sd / mid).to_numpy()); pct15 = (w15.rolling(96).rank(pct=True) * 100).to_numpy()
    d["t15"], d["h15"], d["sq15"] = m15.t.to_numpy(np.int64), m15.h.to_numpy(float), pct15 <= 40
    # 5m BB(21,1.5) persentil 144 bar (dipakai pemicu short PREREG_v3)
    cs = pd.Series(c); sd5 = cs.rolling(21).std(ddof=0); mid5 = cs.rolling(21).mean()
    d["bbr"] = (pd.Series((3 * sd5 / mid5).to_numpy()).rolling(144).rank(pct=True) * 100).to_numpy()
    # 1H & 4H koin (bursa), BTC rezim, breadth — dibaca pada waktu keputusan
    d["h1t"], d["h1rsi"] = h1.t.to_numpy(np.int64), rsi(h1.c.to_numpy(float))
    h4 = h4_of(h1); d["h4t"], d["h4rsi"] = h4.t.to_numpy(np.int64), h4.rsi.to_numpy()
    d["b4t"], d["b4bull"] = btc4.t.to_numpy(np.int64), (btc4.c > btc4.e200).to_numpy()
    d["brt"], d["brv"] = br.t.to_numpy(np.int64), br.breadth.to_numpy()
    d["sym"] = sym
    return d

def at(tb, vals, ts, span, default):
    k = last_closed(tb, ts, span)
    return vals[k] if k >= 0 else default

def long_signals(d):
    """Daftar sinyal entry long per A: (indeks bar entry, harga, waktu keputusan, jenis)."""
    t, o, h, l, c, e21 = d["t"], d["o"], d["h"], d["l"], d["c"], d["e21"]; n = len(t)
    # A1: pullback ke EMA21 5m (low 6 bar terakhir <= EMA21), lalu candle hijau close > EMA21, vol >= 2x
    touch = pd.Series(l - e21).rolling(6).min().to_numpy() <= 0
    a1 = np.flatnonzero(touch & (c > o) & (c > e21) & (d["vr"] >= 2.0))
    A1 = [(i, c[i], t[i] + M5, "close") for i in a1 if i >= 250]
    # A0: bar 15m squeeze (persentil lebar <= 40) -> buy-stop di high bar itu, berlaku selama bar 15m berikutnya
    p = np.searchsorted(d["t15"], t, side="right") - 1          # bar 15m tempat bar 5m berada
    prev = p - 1; ok = prev >= 0
    L = np.where(ok, d["h15"][np.clip(prev, 0, None)], np.nan); sq = ok & d["sq15"][np.clip(prev, 0, None)]
    A0, A2 = [], []
    seen = set()
    for j in np.flatnonzero(sq & (h > L)):
        if j < 250 or p[j] in seen: continue
        seen.add(p[j]); lv = L[j]
        A0.append((j, max(o[j], lv), t[j], "stop"))
        for k in range(j, min(j + 3, n)):                       # A2: tunggu close 5m di atas trigger high (<=3 bar)
            if c[k] > lv: A2.append((k, c[k], t[k] + M5, "close")); break
    return {0: A0, 1: A1, 2: sorted(set(A2))}

def short_signals(d):
    """A0 = pemicu T1+S0 PREREG_v3 (close bar pemicu); A1 = bar berikut close < low pemicu; A2 = retest EMA21 lalu merah (<=12 bar)."""
    t, o, h, l, c, e21, e200 = d["t"], d["o"], d["h"], d["l"], d["c"], d["e21"], d["e200"]; n = len(t)
    bbr_prev = np.r_[np.nan, d["bbr"][:-1]]
    touch = pd.Series(h - e21).rolling(6).max().shift(1).to_numpy() >= 0
    trig = (e21 < e200) & ((e200 - e21) / c <= 0.015) & (bbr_prev <= 40) & touch & (c < o) & (c < e21) & \
           (d["body"] >= 0.2 * d["atr"]) & (d["body"] <= 1.0 * d["atr"]) & (d["vr"] >= 2.0)
    trig[:250] = False
    A0, A1, A2 = [], [], []
    for i in np.flatnonzero(trig):
        A0.append((i, c[i], t[i] + M5, "close"))
        if i + 1 < n and c[i + 1] < l[i]: A1.append((i + 1, c[i + 1], t[i + 1] + M5, "close"))
        for j in range(i + 1, min(i + 13, n)):
            if h[j] >= e21[j] and c[j] < o[j] and c[j] < e21[j]: A2.append((j, c[j], t[j] + M5, "close")); break
    return {0: A0, 1: sorted(set(A1)), 2: sorted(set(A2))}

def h1_pivot_high(d, ts, price):
    """Swing high 1H terakhir yang terkonfirmasi (fraktal 2 bar) sebelum ts dan di atas harga entry; cari mundur 72 bar."""
    m = d.get("_h1hi")
    if m is None:
        h1 = load_h1(d["sym"]); d["_h1hi"] = m = (h1.t.to_numpy(np.int64), h1.h.to_numpy(float))
    tt, hh = m; k = last_closed(tt, ts, H)
    for j in range(k - 2, max(k - 74, 1), -1):
        if hh[j] >= hh[j - 2:j + 3].max() and hh[j] > price: return hh[j]
    return None

def stop_loss(d, i, kind, price, side, B):
    """SL awal. Entry close: 12 bar s/d bar entry. Entry stop (A0 long): 12 bar SEBELUM bar fill."""
    lo, hi = (i - 11, i + 1) if kind == "close" else (i - 12, i)
    a = d["atr"][i if kind == "close" else i - 1]
    if side > 0:
        sl = d["l"][lo:hi].min() * 0.998
        if B == 1: sl = min(sl, price - 1.5 * a)
    else:
        sl = max(d["h"][lo:hi].max(), d["e200"][i if kind == "close" else i - 1]) * 1.002
        if B == 1: sl = max(sl, price + 1.5 * a)
        if B == 2:
            ph = h1_pivot_high(d, d["t"][i] + (M5 if kind == "close" else 0), price)
            if ph is None: return None
            sl = ph * 1.002
    return sl

# ---------------------------------------------------------------- exit D0/D1/D2
def exit_sim(d, i, kind, price, sl, side, Dm):
    t, o, h, l, c = d["t"], d["o"], d["h"], d["l"], d["c"]
    dist = (price - sl) / price * side
    N = 1 / (dist + FEE2); ee = price * (1 + side * SLIP)
    hold = (24 if Dm == 2 else 72) * H; t0 = t[i]
    trail = False; part = 0.0; frac = 1.0; mfe = 0.0; nP = 3
    be = price * (1 + side * 0.0022)
    tp = ee * (1 + side * (2 + N * FEE2) / N) if Dm == 2 else None
    start = i if kind == "stop" else i + 1
    xp, why, xt = None, None, None
    for j in range(start, len(t)):
        if t[j] >= t0 + hold: xp, why, xt = c[j - 1], "hold", t[j]; break
        if (side > 0 and l[j] <= sl) or (side < 0 and h[j] >= sl):
            xp = (min(sl, o[j]) if side > 0 else max(sl, o[j])) if j > i else sl
            why = "sl+" if (trail or frac < 1) else "sl"; xt = t[j] + M5; break
        if j == i: continue                                      # bar fill buy-stop: hanya cek SL (asumsi terburuk)
        fav = h[j] / ee - 1 if side > 0 else 1 - l[j] / ee; Rn = N * fav - N * FEE2; mfe = max(mfe, N * fav)
        if Dm == 0 and Rn >= 1.5: trail = True
        if Dm == 1:
            if Rn >= 1.0: sl = max(sl, be) if side > 0 else min(sl, be)
            if Rn >= 2.0: trail = True
        if Dm == 2 and frac == 1.0 and Rn >= 2.0:
            xe = tp * (1 - side * SLIP); part = 0.5 * (N * ((xe / ee - 1) * side) - N * FEE2); frac = 0.5
            sl = max(sl, be) if side > 0 else min(sl, be); trail = True
        if trail and j - nP > i:
            k = j - nP
            if side > 0 and l[k] == l[k - nP:k + nP + 1].min(): sl = max(sl, be, l[k] * 0.998)
            if side < 0 and h[k] == h[k - nP:k + nP + 1].max(): sl = min(sl, be, h[k] * 1.002)
    else: xp, why, xt = c[-1], "data_habis", t[-1] + M5
    xe = xp * (1 - side * SLIP); r = N * ((xe / ee - 1) * side) - N * FEE2
    return {"R": part + frac * r, "why": why, "exit_t": int(xt), "mfe": mfe, "dist": dist}

# ---------------------------------------------------------------- satu koin, semua hari, semua kombinasi seleksi
LONG_COMBOS = [(A, B, C) for A in range(3) for B in range(2) for C in range(4)]
SHORT_COMBOS = [(A, B, C, E) for A in range(3) for B in range(3) for C in range(4) for E in range(2)]

def filt_long(d, ts, C):
    if C in (1, 3) and not at(d["b4t"], d["b4bull"], ts, 4 * H, False): return False
    if C in (2, 3):
        r = at(d["h1t"], d["h1rsi"], ts, H, 0)
        if not (55 <= r <= 60): return False
    return True

def filt_short(d, ts, C):
    if at(d["b4t"], d["b4bull"], ts, 4 * H, True): return False     # semua C short: BTC 4H < EMA200
    if C in (1, 3) and not (at(d["brt"], d["brv"], ts, 4 * H, 1.0) < 0.40): return False
    if C in (2, 3) and not (at(d["h4t"], d["h4rsi"], ts, 4 * H, 100) <= 55): return False
    return True

def coin_rows(args):
    sym, per, arm, combos, T0s = args
    G = _G
    d = series(sym, per, G["btc4"], G["br"])
    if d is None: return to_df([]), []
    side = 1 if arm == "long" else -1
    sig = long_signals(d) if side > 0 else short_signals(d)
    t = d["t"]; rows, have = [], []
    memo = {}; sts = {A: np.array([x[2] for x in v], dtype=np.int64) for A, v in sig.items()}
    for T0 in T0s:
        # data 5m harus menutup jendela pantau (T0-6j .. T0+16j)
        a, b = np.searchsorted(t, [T0 - 6 * H, T0 + 16 * H])
        if b - a < (22 * 12) * 0.9: continue
        have.append(T0)
        for cb in combos:
            A, B, C = cb[:3]; E = cb[3] if len(cb) > 3 else 0
            w_end = T0 + (6 if E == 1 else 16) * H
            k0, k1 = np.searchsorted(sts[A], [T0, w_end], side="right")
            for (i, price, ts, kind) in sig[A][k0:k1]:
                if ts <= T0 or ts > w_end: continue
                if kind == "stop" and (t[i] < T0 or t[i] + M5 > w_end): continue
                sl = stop_loss(d, i, kind, price, side, B)
                if sl is None: continue
                dist = (price - sl) / price * side
                if not (0.003 <= dist <= 0.08): continue
                if not (filt_long(d, ts, C) if side > 0 else filt_short(d, ts, C)): continue
                for Dm in range(3):
                    key = (i, kind, round(sl, 12), Dm)
                    if key not in memo: memo[key] = exit_sim(d, i, kind, price, sl, side, Dm)
                    r = memo[key]
                    rows.append((sym, T0, A, B, C, E, Dm, int(ts), r["R"], r["mfe"], r["dist"], r["why"], r["exit_t"]))
                break
    return to_df(rows), [(sym, T0) for T0 in have]

COLS = ["sym", "T0", "A", "B", "C", "E", "D", "entry_t", "R", "mfe", "dist", "why", "exit_t"]
def to_df(rows):
    df = pd.DataFrame(rows, columns=COLS)
    for k in "ABCED": df[k] = df[k].astype(np.int8)
    for k in ("R", "mfe", "dist"): df[k] = df[k].astype(np.float32)
    df["why"] = df.why.astype("category"); return df

_G = {}
def _init(per):
    h1 = load_h1("BTCUSDT"); _G["btc4"] = h4_of(h1); _G["br"] = breadth_table()

def run(arm, per, combos=None, syms=None, workers=4):
    T0s = days(per)
    combos = combos or (LONG_COMBOS if arm == "long" else SHORT_COMBOS)
    syms = syms or universe()
    jobs = [(s, per, arm, combos, T0s) for s in syms]
    rows, have, nr = [], [], 0
    with ProcessPoolExecutor(workers, initializer=_init, initargs=(per,)) as ex:
        for k, (r, hv) in enumerate(ex.map(coin_rows, jobs, chunksize=2)):
            rows.append(r); have += hv; nr += len(r)
            if k % 50 == 0: print(arm, per, "koin", k, "/", len(jobs), "baris", nr, flush=True)
    df = pd.concat(rows, ignore_index=True); df["why"] = df.why.astype("category")
    return df, pd.DataFrame(have, columns=["sym", "T0"])

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        breadth_table(); allk0 = []
        for per in PERIODS:
            L = daily_lists(per); allk0 += [[s, T0] for T0, x in L.items() for s in x["K0"]]
        json.dump(allk0, open(os.path.join(LAB, "k0_days.json"), "w")); print("K0 hari-koin", len(allk0))
    elif cmd == "run":
        arm, per = sys.argv[2], sys.argv[3]
        if per != "disc": sys.exit("val/hold/bersih hanya lewat lab_select.py")
        df, have = run(arm, per)
        df.to_pickle(os.path.join(LAB, f"rows_{arm}_{per}.pkl")); have.to_pickle(os.path.join(LAB, f"have_{arm}_{per}.pkl"))
        print("SELESAI", arm, per, len(df), flush=True)

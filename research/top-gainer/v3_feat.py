"""Fitur v3 (aturan Nanda): keselarasan harga vs EMA200 di 4H, 1H, 15m + struktur 1H (HH/HL vs LH/LL).
Semua dihitung dari bar yang SUDAH selesai saat entry (tanpa melihat masa depan)."""
import os, json, numpy as np, pandas as pd
from bitget import cached, DATA
from ind import ema, resample
H, M15 = 3_600_000, 900_000

def meta(tag):
    return json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))

def above(t, c, e, te, width):
    """+1 jika close bar terakhir yang selesai <= te di atas EMA, -1 di bawah, 0 jika belum ada data."""
    k = np.searchsorted(t, te - width, side="right") - 1
    return np.where(k >= 0, np.where(c[np.clip(k, 0, None)] > e[np.clip(k, 0, None)], 1, -1), 0)

def structure(h1, te, n=3):
    """+1 = HH & HL (dua pivot terakhir), -1 = LH & LL, 0 = campuran. Pivot fraktal n bar kiri-kanan, terkonfirmasi n bar."""
    t, h, l = h1.t.to_numpy(), h1.h.to_numpy(), h1.l.to_numpy(); L = len(h)
    ph = [i for i in range(n, L - n) if h[i] == h[i - n:i + n + 1].max()]
    pl = [i for i in range(n, L - n) if l[i] == l[i - n:i + n + 1].min()]
    out = []
    for x in np.atleast_1d(te):
        done = np.searchsorted(t, x - H, side="right") - 1  # indeks bar 1H terakhir yang selesai
        a = [i for i in ph if i + n <= done][-2:]; b = [i for i in pl if i + n <= done][-2:]
        if len(a) < 2 or len(b) < 2: out.append(0); continue
        up = h[a[1]] > h[a[0]] and l[b[1]] > l[b[0]]; dn = h[a[1]] < h[a[0]] and l[b[1]] < l[b[0]]
        out.append(1 if up else -1 if dn else 0)
    return np.array(out)

def features(df, tag):
    """df: baris trade dengan kolom sym, T, entry_t. Mengembalikan DataFrame a4, a1, a15, st (index sama)."""
    m = meta(tag); res = pd.DataFrame(0, index=df.index, columns=["a4", "a1", "a15", "st"])
    for (sym, T), g in df.groupby(["sym", "T"]):
        p = os.path.join(DATA, f"{sym}_1H_{m['start']}_{m['end']}.pkl")
        if not os.path.exists(p): continue
        m15 = cached(sym, "15m", T - 52 * H, T + 90 * H)
        h1 = pd.concat([pd.read_pickle(p), resample(m15, H)]).drop_duplicates("t", keep="first").sort_values("t").reset_index(drop=True)
        h4 = resample(h1, 4 * H)
        te = g.entry_t.to_numpy()
        res.loc[g.index, "a4"] = above(h4.t.to_numpy(), h4.c.to_numpy(), ema(h4.c.to_numpy(), 200), te, 4 * H)
        res.loc[g.index, "a1"] = above(h1.t.to_numpy(), h1.c.to_numpy(), ema(h1.c.to_numpy(), 200), te, H)
        # 15m: EMA200 dimatangkan dari 1H→ pakai seri 15m sendiri (≥208 bar sebelum entry)
        res.loc[g.index, "a15"] = above(m15.t.to_numpy(), m15.c.to_numpy(), ema(m15.c.to_numpy(dtype=float), 200), te, M15)
        res.loc[g.index, "st"] = structure(h1, te)
    return res

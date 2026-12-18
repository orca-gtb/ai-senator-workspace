"""Bedah trade nyata Nanda (Okt 2026) dari riwayat posisi Bitget. Waktu WIB (UTC+7)."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import cached
from ind import ema, rsi
H = 3_600_000
T = [  # sym, side, lev, entry, exit, buka WIB, tutup WIB, pnl
 ("AXSUSDT","S",5,1.330,1.212,"2026-10-05 07:32:43","2026-10-07 09:00:28",2.1674),
 ("SAFEUSDT","L",7,0.1199,0.1156,"2026-10-05 07:46:49","2026-10-05 22:45:52",-0.7697),
 ("CARVUSDT","L",None,0.05116,0.04933,"2026-10-05 08:36:05","2026-10-06 01:02:59",-0.5013),
 ("MOVRUSDT","L",5,2.0880,2.0312,"2026-10-05 22:22:47","2026-10-05 22:40:14",-0.7006),
 ("龙虾USDT","L",3,0.072872,0.067636,"2026-10-07 09:08:30","2026-10-07 12:32:34",-0.6507),
 ("NMRUSDT","L",None,16.974,15.924,"2026-10-07 09:14:35","2026-10-07 09:50:38",-0.8558),
 ("BTCUSDT","S",None,83131.0,83369.7,"2026-10-07 21:26:15","2026-10-07 22:50:44",-1.1852),
 ("QUSDT","L",6,0.032433,0.036943,"2026-10-13 07:55:32","2026-10-13 15:38:03",2.4423),
 ("QUSDT","L",None,0.039409,0.038671,"2026-10-13 16:34:43","2026-10-13 16:47:09",-0.5895),
 ("PONSUSDT","L",None,0.32677,0.32021,"2026-10-14 09:58:24","2026-10-14 19:30:29",-0.378),
 ("QUSDT","L",10,0.045904,0.048623,"2026-10-14 09:59:20","2026-10-14 20:28:49",1.707),
 ("CTUSDT","L",20,0.37991,0.37230,"2026-10-14 19:43:16","2026-10-15 03:29:26",-0.8263),
 ("NAORISUSDT","L",10,0.03073,0.03033,"2026-10-17 08:24:10","2026-10-17 13:35:55",-0.416),
 ("OUSDT","L",None,0.4597,0.4521,"2026-10-17 08:32:09","2026-10-17 14:19:58",-0.5719),
 ("SANDUSDT","L",None,0.06380,0.06225,"2026-10-17 21:46:12","2026-10-17 23:00:00",-0.8275),
 ("NMRUSDT","L",20,12.589,12.500,"2026-10-17 22:45:05","2026-10-17 22:46:09",-0.5619),
]
def ms(s): return int((pd.Timestamp(s) - pd.Timedelta(hours=7)).value // 1_000_000)
def at(df, t, gms):  # bar terakhir yang sudah close sebelum t
    x = df[df.t + gms <= t]; return x.index[-1]
rows = []
for sym, side, lev, en, ex, o, c, pnl in T:
    t0, t1 = ms(o), ms(c); sg = 1 if side == "L" else -1
    m5 = cached(sym, "5m", t0 - 40*H, t0 + 30*H).reset_index(drop=True)
    m15 = cached(sym, "15m", t0 - 60*H, t0).reset_index(drop=True)
    h1 = cached(sym, "1H", t0 - 260*H, t0).reset_index(drop=True)
    h4 = cached(sym, "4H", t0 - 1000*H, t0).reset_index(drop=True)
    cc = m5.c.to_numpy(); e21, e200 = ema(cc, 21), ema(cc, 200); r5 = rsi(cc)
    mid = pd.Series(cc).rolling(21).mean(); sd = pd.Series(cc).rolling(21).std(ddof=0)
    bbw = (2 * 1.5 * sd / mid * 100).to_numpy()
    i = at(m5, t0, 300_000)
    gap = (e21[i] - e200[i]) / cc[i] * 100
    pct = (bbw[i-287:i+1] < bbw[i]).mean() * 100  # persentil lebar BB vs 24 jam
    # bar sejak EMA21 cross EMA200 searah posisi
    side_ok = np.sign(e21 - e200) == sg; k = i
    while k > 0 and side_ok[k]: k -= 1
    since = (i - k) * 5 if side_ok[i] else -1
    d_e21 = (en / e21[i] - 1) * 100
    rs = {}
    for nm, df, g in [("15m", m15, 900_000), ("1H", h1, H), ("4H", h4, 4*H)]:
        j = at(df, t0, g); rr = rsi(df.c.to_numpy()); rs[nm] = round(rr[j]); rs[nm+"_e200"] = df.c[j] > ema(df.c.to_numpy(), 200)[j]
    h4c = h4[h4.t + 4*H <= t0]; vr4 = (h4c.q.iloc[-18:] / h4c.q.rolling(30).mean().shift(1).iloc[-18:]).max()
    chg24 = (cc[i] / cc[max(0, i-288)] - 1) * 100
    f = m5[(m5.t >= t0) & (m5.t < t0 + 24*H)]
    mfe = ((f.h.max() / en - 1) if sg > 0 else (1 - f.l.min() / en)) * 100
    mae = ((f.l.min() / en - 1) if sg > 0 else (1 - f.h.max() / en)) * 100
    rows.append(dict(sym=sym.replace("USDT",""), side=side, buka=o[5:16], hasil=round(pnl,2), gerak=round(sg*(ex/en-1)*100,2),
        jam=round((t1-t0)/H,1), gap_ema=round(gap,2), bb_pct=round(pct), sejak_cross_m=since, jarak_e21=round(d_e21,2),
        rsi5=round(r5[i]), rsi15=rs["15m"], rsi1h=rs["1H"], rsi4h=rs["4H"], **{"1H>E200": rs["1H_e200"], "4H>E200": rs["4H_e200"]},
        vol4h_max=round(vr4,1), chg24=round(chg24,1), mfe24=round(mfe,1), mae24=round(mae,1)))
df = pd.DataFrame(rows); pd.set_option("display.width", 250)
print(df.to_string(index=False))

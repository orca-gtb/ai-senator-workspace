"""Simulasi satu kandidat sesuai PREREG v0. Semua waktu ms UTC."""
import numpy as np
from ind import ema, rsi, atr
FEE, SLIP = 0.0006, 0.0005
M5, M15 = 300_000, 900_000

def trigger_1m(m1, T):
    """Waktu (ms) saat +2% tercapai, atau None."""
    t, o, h = m1.t.to_numpy(), m1.o.to_numpy(), m1.h.to_numpy()
    for i in range(len(t)):
        if not (T <= t[i] < T + 50 * 60_000): continue
        b = o[i]
        if h[i:i + 3].max() >= b * 1.01:
            w = h[i:i + 15]; k = np.argmax(w >= b * 1.02) if (w >= b * 1.02).any() else -1
            if k >= 0: return int(t[i + k]) + 60_000
    return None

def simulate(m5, m15, start_ms, deadline_ms, hold_ms=72 * 3600_000):
    """Entry pertama setelah start_ms. Return dict trade atau None."""
    t, h, l, c = (m5[k].to_numpy() for k in "thlc")
    e21, e200 = ema(c, 21), ema(c, 200)
    r5 = rsi(c); a5 = atr(h, l, c); q = m5.q.to_numpy()
    for i in range(201, len(t)):
        close_t = t[i] + M5
        if close_t <= start_ms: continue
        if close_t > deadline_ms: return None
        if not (c[i] > e21[i] and e21[i] > e200[i] and l[i - 1] <= e21[i - 1]): continue
        entry = c[i]; sl = l[i - 5:i + 1].min() * 0.998; dist = (entry - sl) / entry
        if not (0.003 <= dist <= 0.08): continue
        N = 1 / (dist + 0.0012); ee = entry * (1 + SLIP)
        feat = {"rsi5": r5[i], "gap_atr": (e21[i] - e200[i]) / a5[i] if a5[i] else np.nan,
                "volr": q[i - 11:i + 1].sum() / max(q[i - 288:i - 11].mean() * 12, 1e-9) if i > 300 else np.nan, "dist": dist}
        # 15m EMA untuk exit lelah
        t15, c15 = m15.t.to_numpy(), m15.c.to_numpy(); f21, f200 = ema(c15, 21), ema(c15, 200)
        trail = False; exit_p = None; why = "hold72"
        for j in range(i + 1, len(t)):
            if t[j] >= t[i] + hold_ms: exit_p = c[j - 1]; break
            if l[j] <= sl: exit_p = min(sl, m5.o.iat[j]); why = "sl+" if trail else "sl"; break
            unreal = N * (h[j] / ee - 1) - N * FEE * 2
            if unreal >= 1.5: trail = True
            if trail: sl = max(sl, entry * 1.0022, l[max(0, j - 11):j + 1].min())
            # lelah: cross bawah EMA21<EMA200 di 15m yang selesai dalam bar ini
            k = np.searchsorted(t15, t[j] + M5 - M15, side="right") - 1
            if k > 200 and f21[k] < f200[k] and f21[k - 1] >= f200[k - 1] and t15[k] + M15 <= t[j] + M5 and t15[k] > t[i]:
                exit_p = c[j]; why = "lelah"; break
        else:
            exit_p = c[-1]; why = "data_habis"
        xe = exit_p * (1 - SLIP); pnl = N * (xe / ee - 1) - N * FEE * 2
        return {"entry_t": int(close_t), "entry": entry, "exit": exit_p, "why": why, "R": pnl, "lev": N / 3, **feat}
    return None

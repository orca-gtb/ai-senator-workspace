import numpy as np, pandas as pd
def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()
def rsi(x, n=14):
    s = pd.Series(x); d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return (100 - 100 / (1 + up / dn.replace(0, np.nan))).fillna(100).to_numpy()
def atr(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    return pd.Series(tr).ewm(alpha=1/n, adjust=False).mean().to_numpy()
def resample(df, ms):
    g = df.assign(k=(df.t // ms) * ms).groupby("k")
    return pd.DataFrame({"t": g.t.first().index, "o": g.o.first().values, "h": g.h.max().values, "l": g.l.min().values, "c": g.c.last().values, "q": g.q.sum().values})

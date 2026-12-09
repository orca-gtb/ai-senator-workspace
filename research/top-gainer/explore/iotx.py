import os, sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bitget import candles
from ind import ema, rsi
H=3_600_000; now=int(time.time()*1000)
h1=candles("IOTXUSDT","1H",now-40*24*H,now).sort_values("t").reset_index(drop=True)
h1["wib"]=pd.to_datetime(h1.t+7*H,unit="ms").dt.strftime("%m-%d %H:%M"); h1["chg"]=(h1.c/h1.o-1)*100
h1["vr"]=h1.q/h1.q.rolling(48).mean().shift(1)
print("1H bar terbesar (40 hari):"); print(h1.reindex(h1.chg.abs().sort_values(ascending=False).index).head(8)[["wib","o","h","l","c","chg","vr"]].round(4).to_string(index=False))
d=h1.c.to_numpy(); print("\nharga 40 hari: awal", d[0], "min", h1.l.min(), "max", h1.h.max(), "akhir", d[-1])
print("\n24 jam terakhir per jam:"); print(h1.tail(30)[["wib","o","h","l","c","chg","vr"]].round(5).to_string(index=False))

"""Tahap 2: kandidat B2 (24h% >= -3% pada 07:00 WIB) + kontrol acak. Lihat PREREG_v5b_B2.md.
  python3 b2_cands.py <tag> [<tag> ...]     -> data/v2b_cands_<tag>.json  (format sama dengan v1_cands: long / ctrl)
"""
import os, sys, json, random, pandas as pd
from bitget import DATA

H, D, DAYS = 3_600_000, 86_400_000, 75

def meta(tag):
    return json.load(open(os.path.join(DATA, "meta.json" if tag == "disc" else f"meta_{tag}.json")))

def build(tag):
    m = meta(tag); END, START = m["end"], m["start"]; rwa = set(json.load(open(os.path.join(DATA, "rwa.json"))))
    Ts = [END - (DAYS - k) * D - H for k in range(DAYS)]
    by_day = {T: [] for T in Ts}; elig = {T: [] for T in Ts}
    for s in m["symbols"]:
        sym = s["symbol"]
        if sym in rwa: continue
        p = os.path.join(DATA, f"{sym}_1H_{START}_{END}.pkl")
        if not os.path.exists(p): continue
        h1 = pd.read_pickle(p)
        if len(h1) < 900: continue
        c = dict(zip(h1.t, h1.c)); first = h1.t.iat[0]
        for di, T in enumerate(Ts):
            if first > T - 35 * D or T not in c or (T - 24 * H) not in c: continue
            ch24 = c[T] / c[T - 24 * H] - 1
            ch7 = c[T] / c[T - 168 * H] - 1 if (T - 168 * H) in c else None
            info = {"sym": sym, "T": int(T), "day": di, "ch24": round(ch24, 4), "ch7d": None if ch7 is None else round(ch7, 4)}
            elig[T].append(info)
            if ch24 >= -0.03: by_day[T].append(info)
    rnd = random.Random(7); longs, ctrl = [], []
    for T in Ts:
        longs += sorted(by_day[T], key=lambda x: -x["ch24"])
        ctrl += rnd.sample(elig[T], min(len(by_day[T]), len(elig[T])))
    return {"long": longs, "ctrl": ctrl, "def": "B2: 24h% >= -3% pada close bar 23:00 UTC (07:00 WIB)"}

if __name__ == "__main__":
    for tag in sys.argv[1:]:
        r = build(tag); json.dump(r, open(os.path.join(DATA, f"v2b_cands_{tag}.json"), "w"))
        n = pd.Series([x["T"] for x in r["long"]]).value_counts()
        print(tag, "B2", len(r["long"]), "kontrol", len(r["ctrl"]), "per hari median", int(n.median()), flush=True)

"""Uji v3 di periode Feb–Apr 2026 sesuai PREREG_v3. Jalankan SEKALI setelah: python3 v1.py fetch v3."""
import os, sys, json, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "explore"))
from bitget import DATA
from v1 import prep
from ind import atr
from v1_report import stats
from v1_eval import checks
from regime import regime_at, btc4h
from diag_core import entries, swing_exit

PICK = {"long": [("UTAMA", 0, 1)], "short": [("UTAMA", 1, 0)]}   # (label, trig, setup), exit selalu X1
SECONDARY = {"long": [("SEKUNDER pemicu Nanda T1", 1, 1)]}

def run(tag="v3"):
    cd = json.load(open(os.path.join(DATA, f"v1_cands_{tag}.json")))
    jobs = [("long", 1, c) for c in cd["long"]] + [("short", -1, c) for c in cd["short"]] + \
           [("ctrl_long", 1, c) for c in cd["ctrl"]] + [("ctrl_short", -1, c) for c in cd["ctrl"]]
    variants = {(tr, se) for v in (PICK, SECONDARY) for lst in v.values() for _, tr, se in lst}
    def one(job):
        grp, side, c = job
        try: d = prep(c["sym"], c["T"])
        except Exception: return []
        if d is None: return []
        d["atr"] = atr(d["h"], d["l"], d["c"]); out = []
        for tr, se in variants:
            for i in entries(d, c["T"], side, tr, se):
                r = swing_exit(d, i, side)
                if r: out.append({"grp": grp, "sym": c["sym"], "T": c["T"], "trig": tr, "setup": se, **r}); break
        return out
    with ThreadPoolExecutor(8) as ex: rows = sum(ex.map(one, jobs), [])
    return pd.DataFrame(rows)

def verdict(df, side, label, tr, se):
    m = lambda g: df[(df.grp == g) & (df.trig == tr) & (df.setup == se)].sort_values("entry_t")
    t, c = m(side), m("ctrl_" + side); s, sc = stats(t.R), stats(c.R); ck = checks(s, sc)
    other = all(v for k, v in ck.items() if k != "n>=60")
    v = "LOLOS" if all(ck.values()) else ("INDIKATIF" if other and s["n"] >= 30 else ("BELUM CUKUP DATA" if s["n"] < 30 else "GAGAL"))
    print(f"\n=== {label} {side.upper()} T{tr} S{se} X1 -> {v}"); print("strategi:", s); print("kontrol :", sc)
    for k, ok in ck.items(): print(f"  {'OK ' if ok else 'X  '} {k}")
    if len(t): print(t.assign(b=pd.to_datetime(t.entry_t, unit="ms").dt.strftime("%Y-%m")).groupby("b").R.agg(["count", "mean", "sum"]).round(2).to_string()); print("exit:", t.why.value_counts().to_dict())
    return dict(side=side, label=label, trig=tr, setup=se, stats=s, ctrl=sc, checks=ck, vonis=v)

if __name__ == "__main__":
    p = os.path.join(DATA, "v3_trades.pkl")
    if not os.path.exists(p): run().to_pickle(p)
    df = pd.read_pickle(p)
    df["side"] = np.where(df.grp.str.endswith("long"), 1, -1); df["btc"] = regime_at(df.entry_t.to_numpy(), btc4h())
    df = df[df.btc == df.side]   # gerbang arah BTC
    out = [verdict(df, s, *v) for s, lst in PICK.items() for v in lst]
    print("\n######## SEKUNDER (tidak menentukan vonis)")
    out += [verdict(df, s, *v) for s, lst in SECONDARY.items() for v in lst]
    json.dump(out, open(os.path.join(DATA, "v3_eval.json"), "w"), indent=1, default=str)

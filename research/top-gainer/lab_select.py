"""Sebastian Lab Batch 1 — seleksi versi, kontrol acak 5 seed, cek PASS. Aturan: PREREG_batch1.md.

  python3 lab_select.py disc <long|short>     # semua 216 versi di Discovery (boleh dilihat)
  python3 lab_select.py val <long|short>      # SEKALI: lolos discovery -> Validation -> 5 finalis
  python3 lab_select.py hold <long|short>     # SEKALI: finalis + baseline + kontrol di Holdout
  python3 lab_select.py bersih <long|short>   # SEKALI: finalis + baseline + kontrol di Holdout-Bersih
val/hold/bersih menolak jalan kalau PREREG_batch1.md belum di-commit berstatus DIKUNCI atau berkas berbeda dari HEAD.
"""
import os, sys, json, subprocess, itertools, numpy as np, pandas as pd
import lab_engine as E

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "hasil")
SEEDS = [1, 2, 3, 4, 5]
PASS = dict(n=60, exp=0.15, PF=1.3, beat=0.20, maxDD=25.0, month=0.40)

def vid(arm, v): return ("K{}A{}B{}C{}D{}" if arm == "long" else "A{}B{}C{}D{}E{}").format(*v)
def versions(arm):
    if arm == "long": return list(itertools.product(range(3), range(3), range(2), range(4), range(3)))   # K A B C D
    return list(itertools.product(range(3), range(3), range(4), range(3), range(2)))                     # A B C D E
BASE = {"long": (0, 0, 0, 0, 0), "short": (0, 0, 0, 0, 0)}

def combo_of(arm, v):
    """(A,B,C,E,D) baris mesin untuk versi v."""
    if arm == "long": K, A, B, C, Dm = v; return A, B, C, 0, Dm
    A, B, C, Dm, Ev = v; return A, B, C, Ev, Dm

def stats(g):
    g = g.sort_values(["entry_t", "sym"]); r = g.R.to_numpy(float)
    if not len(r): return dict(n=0)
    eq = np.cumsum(r); dd = float((np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max())
    w, lo = r[r > 0], r[r <= 0]; tot = float(r.sum())
    mon = g.assign(m=pd.to_datetime(g.T0, unit="ms").dt.strftime("%Y-%m")).groupby("m").R.sum()
    return dict(n=int(len(r)), win=round(100 * len(w) / len(r), 1), exp=round(float(r.mean()), 3), total=round(tot, 1),
                PF=round(float(w.sum() / -lo.sum()), 2) if lo.sum() < 0 else 99.0, maxDD=round(dd, 1),
                bulan_maks=round(float(mon.max() / tot), 2) if tot > 0 else None)

# ------------------------------------------------------------ himpunan kandidat & kontrol per hari
def cand_sets(arm, per, have):
    L = E.lists(per); hv = set(map(tuple, have[["sym", "T0"]].to_numpy().tolist()))
    sets = {}
    for T0, x in L.items():
        T0 = int(T0); elig = [s for s in x["elig"] if (s, T0) in hv]
        keys = ["K0", "K1", "K2"] if arm == "long" else ["short"]
        for i, k in enumerate(keys):
            sets.setdefault(i, {})[T0] = ([s for s in x[k] if (s, T0) in hv], elig)
    return sets

def control_days(sets_k, seed, salt):
    rng = np.random.default_rng(seed * 1000 + salt); out = []
    for T0 in sorted(sets_k):
        cand, elig = sets_k[T0]; pool = sorted(set(elig) - set(cand)); n = min(len(cand), len(pool))
        if n: out += [(s, T0) for s in rng.choice(pool, n, replace=False)]
    return out

def evaluate(arm, per, rows, have, vlist):
    sets = cand_sets(arm, per, have)
    rows = rows.assign(key=list(zip(rows.sym, rows.T0)))
    grp = {k: g for k, g in rows.groupby(["A", "B", "C", "E", "D"])}
    cand_keys = {k: {(s, T0) for T0, (c, _) in v.items() for s in c} for k, v in sets.items()}
    ctrl_keys = {k: [control_days(v, sd, k) for sd in SEEDS] for k, v in sets.items()}
    out = []
    for v in vlist:
        kk = v[0] if arm == "long" else 0
        g = grp.get(combo_of(arm, v))
        if g is None: g = rows.iloc[:0]
        mine = g[g.key.isin(cand_keys[kk])]
        ctl = pd.concat([g[g.key.isin(set(cs))] for cs in ctrl_keys[kk]])   # 5 seed digabung
        s = stats(mine); c = stats(ctl) if len(ctl) else dict(n=0)
        out.append({"versi": vid(arm, v), **s, "ktrl_n": c.get("n", 0), "ktrl_exp": c.get("exp"),
                    "selisih": round(s["exp"] - c["exp"], 3) if s.get("n") and c.get("n") else None,
                    "kandidat_hari": sum(len(x[0]) for x in sets[kk].values())})
    return pd.DataFrame(out), {"ctrl": ctrl_keys, "cand": cand_keys}

def pass_checks(r):
    ck = {"n>=60": r.get("n", 0) >= PASS["n"], "exp>=+0.15": (r.get("exp") or -9) >= PASS["exp"],
          "PF>=1.3": (r.get("PF") or 0) >= PASS["PF"], "beat_ktrl>=0.20": (r.get("selisih") if r.get("selisih") is not None else -9) >= PASS["beat"],
          "maxDD<=25": (r.get("maxDD") if r.get("maxDD") is not None else 99) <= PASS["maxDD"],
          "bulan<=40%": r.get("bulan_maks") is not None and r["bulan_maks"] <= PASS["month"]}
    return ck, all(ck.values())

def factor_effects(arm, tab):
    """Efek per faktor: rata-rata selisih exp (level x - level 0) pada versi yang faktor lainnya sama."""
    names = "KABCD" if arm == "long" else "ABCDE"
    t = tab.copy()
    for i, f in enumerate(names): t[f] = t.versi.str.extract(f"{f}(\\d)")[0].astype(int)
    out = []
    for f in names:
        others = [x for x in names if x != f]
        base = t[t[f] == 0].set_index(others).exp
        for lv in sorted(t[f].unique()):
            if lv == 0: continue
            cur = t[t[f] == lv].set_index(others).exp
            diff = (cur - base).dropna()
            out.append({"faktor": f, "level": lv, "selisih_exp_vs_0": round(float(diff.mean()), 3), "pasangan": int(len(diff)),
                        "lebih_baik_%": round(100 * float((diff > 0).mean()), 1),
                        "rata_exp_level": round(float(t[t[f] == lv].exp.mean()), 3), "rata_exp_level0": round(float(t[t[f] == 0].exp.mean()), 3)})
    return pd.DataFrame(out)

# ------------------------------------------------------------ penjaga
def guard(stage, arm):
    pre = os.path.join(HERE, "PREREG_batch1.md")
    txt = open(pre).read()
    if "STATUS: DIKUNCI" not in txt: sys.exit("PREREG_batch1.md belum berstatus DIKUNCI.")
    diff = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", pre, "lab_engine.py", "lab_select.py"], cwd=HERE).returncode
    if diff: sys.exit("PREREG/mesin berbeda dari commit HEAD: commit dulu sebelum membuka data uji.")
    out = os.path.join(OUT, f"lab_b1_{arm}_{stage}.json")
    if os.path.exists(out): sys.exit(f"{out} sudah ada: tahap {stage} hanya boleh dijalankan SEKALI.")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    return out, head

def rows_for(arm, per, vlist):
    p = os.path.join(E.LAB, f"rows_{arm}_{per}.pkl")
    if per == "disc" and os.path.exists(p): return pd.read_pickle(p), pd.read_pickle(os.path.join(E.LAB, f"have_{arm}_{per}.pkl"))
    combos = sorted({combo_of(arm, v) for v in vlist})
    combos = [(A, B, C) if arm == "long" else (A, B, C, Ev) for A, B, C, Ev, _ in combos]
    return E.run(arm, per, sorted(set(combos)))

def main():
    stage, arm = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    if stage == "disc":
        rows, have = rows_for(arm, "disc", versions(arm))
        tab, _ = evaluate(arm, "disc", rows, have, versions(arm))
        tab["lolos_disc"] = (tab.n >= 40) & (tab.exp > 0)
        tab.to_csv(os.path.join(OUT, f"lab_b1_{arm}_disc.csv"), index=False)
        factor_effects(arm, tab).to_csv(os.path.join(OUT, f"lab_b1_{arm}_disc_faktor.csv"), index=False)
        print(tab.sort_values("exp", ascending=False).head(25).to_string(index=False))
        print("lolos discovery:", int(tab.lolos_disc.sum()), "dari", len(tab)); return
    out, head = guard(stage, arm)
    disc = pd.read_csv(os.path.join(OUT, f"lab_b1_{arm}_disc.csv"))
    allv = {vid(arm, v): v for v in versions(arm)}; base = BASE[arm]
    if stage == "val":
        surv = [allv[x] for x in disc[disc.lolos_disc].versi]
        vl = sorted(set(surv) | {base})
        rows, have = rows_for(arm, "val", vl)
        tab, _ = evaluate(arm, "val", rows, have, vl)
        tab = tab.merge(disc[["versi", "n", "exp"]].rename(columns={"n": "n_disc", "exp": "exp_disc"}), on="versi")
        rank = tab[tab.versi.isin([vid(arm, v) for v in surv]) & (tab.n >= 15)].sort_values(["exp", "exp_disc"], ascending=False)
        fin = list(rank.versi.head(5))
        res = {"commit": head, "lolos_disc": len(surv), "finalis": fin, "baseline": vid(arm, base), "tabel": tab.to_dict("records")}
    else:
        val = json.load(open(os.path.join(OUT, f"lab_b1_{arm}_val.json")))
        if stage == "bersih" and not os.path.exists(os.path.join(OUT, f"lab_b1_{arm}_hold.json")): sys.exit("hold dulu.")
        per = "hold" if stage == "hold" else "bersih"
        vl = sorted({allv[x] for x in val["finalis"]} | {base})
        rows, have = rows_for(arm, per, vl)
        tab, _ = evaluate(arm, per, rows, have, vl)
        recs = []
        for r in tab.to_dict("records"):
            ck, ok = pass_checks(r); recs.append({**r, "cek": ck, "PASS": ok, "peran": "baseline" if r["versi"] == vid(arm, base) and r["versi"] not in val["finalis"] else "finalis"})
        res = {"commit": head, "periode": per, "finalis": val["finalis"], "baseline": vid(arm, base), "tabel": recs}
    json.dump(res, open(out, "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str)[:6000])

if __name__ == "__main__": main()

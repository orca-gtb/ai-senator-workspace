"""Sebastian Lab Batch 4 — demo #1 short: exit X1 v3 + lantai kunci mulai +3R. Aturan: PREREG_batch4.md.

  python3 lab_b4.py sintetis               # uji mekanik di data buatan (tanpa data pasar)
  python3 lab_b4.py uji <2026-12.csv>      # SEKALI: backtest short + jurnal paper -> hasil/lab_b4.json
`uji` menolak jalan kalau PREREG_batch4.md belum DIKUNCI, berkas berbeda dari HEAD, atau hasil sudah ada.
"""
import os, sys, json, subprocess, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
import lab_engine as E, lab_b3 as B3

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "hasil", "lab_b4.json")
LAB = E.LAB; H, M5 = E.H, E.M5; FEE2, SLIP = E.FEE2, E.SLIP; WIB = 7 * H
JOURNAL_COMMIT = "6100a47cd84d5ad479d256c5ba89df4b1c84473a"   # orca-journal, branch hunter-journal

def exit_hybrid(d, i, price, sl, side, floor_on=True):
    """Salinan baris-per-baris lab_engine.exit_sim(kind='close', Dm=0) + lantai kunci (floor_on).
    Lantai: Rn bersih maks k R utuh, k >= 3 -> stop >= level +(k-1)R bersih. Berlaku mulai bar berikutnya.
    Kembali: R, why, exit_t, mfe_net (maks Rn bersih sampai exit), floor_hit (lantai pernah aktif)."""
    t, o, h, l, c = d["t"], d["o"], d["h"], d["l"], d["c"]
    dist = (price - sl) / price * side
    N = 1 / (dist + FEE2); ee = price * (1 + side * SLIP)
    hold = 72 * H; t0 = t[i]
    trail = False; mfe = -9.0; nP = 3; lock = 0; floor_hit = False
    be = price * (1 + side * 0.0022)
    xp, why, xt = None, None, None
    for j in range(i + 1, len(t)):
        if t[j] >= t0 + hold: xp, why, xt = c[j - 1], "hold", t[j]; break
        if (side > 0 and l[j] <= sl) or (side < 0 and h[j] >= sl):
            xp = min(sl, o[j]) if side > 0 else max(sl, o[j])
            why = "sl+" if trail or floor_hit else "sl"; xt = t[j] + M5; break
        fav = h[j] / ee - 1 if side > 0 else 1 - l[j] / ee; Rn = N * fav - N * FEE2; mfe = max(mfe, Rn)
        if Rn >= 1.5: trail = True
        if trail and j - nP > i:
            k = j - nP
            if side > 0 and l[k] == l[k - nP:k + nP + 1].min(): sl = max(sl, be, l[k] * 0.998)
            if side < 0 and h[k] == h[k - nP:k + nP + 1].max(): sl = min(sl, be, h[k] * 1.002)
        if floor_on:
            kR = int(np.floor(Rn))
            if kR >= 3 and kR - 1 > lock:
                lock = kR - 1; floor_hit = True
                lp = ee * (1 + side * (lock + N * FEE2) / N)
                sl = max(sl, lp) if side > 0 else min(sl, lp)
    else: xp, why, xt = c[-1], "data_habis", t[-1] + M5
    xe = xp * (1 - side * SLIP); r = N * ((xe / ee - 1) * side) - N * FEE2
    return {"R": r, "why": why, "exit_t": int(xt), "mfe_net": mfe, "floor_hit": floor_hit}

# ------------------------------------------------------------------ backtest short
def coin_job(args):
    sym, rows = args
    d = B3.prep(sym)
    if d is None: return [("ERR", sym)]
    out = []
    for ts, T0, Rb3 in rows:
        i = int(np.searchsorted(d["t"], ts - M5))
        if i >= len(d["t"]) or d["t"][i] != ts - M5: out.append(("ERR", sym)); continue
        c = d["c"][i]; sl = B3.sl_b0(d, i, -1)
        a = E.exit_sim(d, i, "close", c, sl, -1, 0)
        x0 = exit_hybrid(d, i, c, sl, -1, floor_on=False); x1 = exit_hybrid(d, i, c, sl, -1, floor_on=True)
        out.append((sym, T0, ts, Rb3, a["R"], x0["R"], x1["R"], x0["mfe_net"], x1["floor_hit"], x1["why"]))
    return out

def short_trades():
    """Sama persis dengan baseline A-short Batch 3: baris b3_base side −1 pada daftar kandidat short (koin-hari 'have')."""
    base = pd.read_pickle(os.path.join(LAB, "b3_base.pkl")); hv = pd.read_pickle(os.path.join(LAB, "b3_have.pkl"))["have"]
    sets = B3.day_sets(); keyS = {(s, T0) for T0, (_, z, _) in sets.items() for s in z if (s, T0) in hv}
    b = base[base.side == -1]
    return b[np.array([k in keyS for k in zip(b.sym, b.T0)])]

def guard():
    pre = os.path.join(HERE, "PREREG_batch4.md")
    if "STATUS: DIKUNCI" not in open(pre).read(): sys.exit("PREREG_batch4.md belum DIKUNCI.")
    files = [pre, "lab_b4.py", "lab_b3.py", "lab_engine.py"]
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *files], cwd=HERE).returncode: sys.exit("berkas berbeda dari HEAD: commit dulu.")
    if os.path.exists(OUT): sys.exit(f"{OUT} sudah ada: Batch 4 hanya boleh dijalankan SEKALI.")
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()

def wibday(ts): return pd.to_datetime(np.asarray(ts) + WIB, unit="ms").strftime("%Y-%m-%d")

def main_uji(csv):
    head = guard(); res = {"commit": head, "journal_commit": JOURNAL_COMMIT}
    # ---- 1. backtest
    b = short_trades(); jobs = [(s, list(zip(g.ts.astype(int), g.T0.astype(int), g.R))) for s, g in b.groupby("sym")]
    rows = []
    B3._init()
    with ProcessPoolExecutor(4, initializer=B3._init) as ex:
        for r in ex.map(coin_job, jobs, chunksize=2): rows += r
    err = [r for r in rows if r[0] == "ERR"]
    bt = pd.DataFrame([r for r in rows if r[0] != "ERR"], columns=["sym", "T0", "ts", "R_b3", "R_engine", "R_x1", "R_hyb", "mfe", "floor_hit", "why"])
    bt["delta"] = bt.R_hyb - bt.R_x1; bt["hari"] = wibday(bt.ts)
    lo = bt[~bt.floor_hit]; hi = bt[bt.floor_hit]
    day = bt.groupby("hari").delta.sum(); tot = float(bt.delta.sum())
    res["backtest"] = {
        "trade": int(len(bt)), "error": len(err),
        "salinan_X1_cocok_engine": float((bt.R_x1 - bt.R_engine).abs().max()), "cocok_batch3": float((bt.R_engine - bt.R_b3).abs().max()),
        "exp_x1": round(float(bt.R_x1.mean()), 4), "exp_hyb": round(float(bt.R_hyb.mean()), 4), "perbaikan_per_trade": round(float(bt.delta.mean()), 4),
        "total_x1": round(float(bt.R_x1.sum()), 1), "total_hyb": round(float(bt.R_hyb.sum()), 1), "perbaikan_total": round(tot, 1),
        "hari_maks": day.idxmax() if len(day) else None, "hari_maks_porsi": round(float(day.max() / tot), 3) if tot > 0 else None,
        "top5_hari": day.sort_values(ascending=False).head(5).round(2).to_dict(),
        "lantai_aktif": {"trade": int(len(hi)), "R_x1": round(float(hi.R_x1.sum()), 1), "R_hyb": round(float(hi.R_hyb.sum()), 1),
                         "lebih_baik": int((hi.delta > 1e-9).sum()), "lebih_buruk": int((hi.delta < -1e-9).sum())},
        "lantai_tidak_aktif": {"trade": int(len(lo)), "selisih_abs_maks": float(lo.delta.abs().max()) if len(lo) else 0.0},
        "mfe_lt3_selisih_abs_maks": float(bt[bt.mfe < 3].delta.abs().max()),
        "per_bulan": bt.assign(b=bt.hari.str[:7]).groupby("b").agg(trade=("delta", "size"), x1=("R_x1", "sum"), hyb=("R_hyb", "sum")).round(1).reset_index().to_dict("records")}
    # ---- 2. jurnal paper
    import bitget
    jd = pd.read_csv(csv); now = int(pd.Timestamp.now("UTC").timestamp() * 1000) // M5 * M5; pr = []
    for r in jd.itertuples(index=False):
        side = 1 if r.arah == "long" else -1
        et = int((pd.Timestamp(f"{r.tanggal_wib} {r.jam_entry_wib}") - pd.Timedelta(hours=7)).timestamp() * 1000)
        df = bitget.candles(r.simbol, "5m", et - 300 * M5, min(et + 73 * H, now))
        t = df.t.to_numpy(np.int64); i = int(np.searchsorted(t, et - M5))
        if df.empty or i >= len(t) or t[i] != et - M5: pr.append({"simbol": r.simbol, "status": "bar entry tidak ketemu"}); continue
        dd = {"t": t, **{k: df[k].to_numpy(float) for k in "ohlc"}}
        x0 = exit_hybrid(dd, i, float(r.entry), float(r.sl), side, False); x1 = exit_hybrid(dd, i, float(r.entry), float(r.sl), side, True)
        pr.append({"tanggal": r.tanggal_wib, "simbol": r.simbol, "akun": r.akun, "R_jurnal": float(r.R), "mfe_jurnal_kotor": float(r.mfe_R),
                   "R_x1": round(x0["R"], 3), "R_hyb": round(x1["R"], 3), "mfe_bersih": round(x0["mfe_net"], 2), "lantai_aktif": x1["floor_hit"],
                   "why_hyb": x1["why"], "status": "ok"})
    p = pd.DataFrame(pr); ok = p[p.status == "ok"]; ph = ok[ok.lantai_aktif]; pl = ok[~ok.lantai_aktif]
    res["paper"] = {"trade": int(len(p)), "ok": int(len(ok)), "total_jurnal": round(float(ok.R_jurnal.sum()), 2),
                    "total_x1": round(float(ok.R_x1.sum()), 2), "total_hyb": round(float(ok.R_hyb.sum()), 2),
                    "selaras_x1_vs_jurnal_median": round(float((ok.R_x1 - ok.R_jurnal).abs().median()), 3),
                    "lantai_aktif": ph[["tanggal", "simbol", "mfe_bersih", "R_jurnal", "R_x1", "R_hyb"]].to_dict("records"),
                    "lantai_tidak_aktif_selisih_abs_maks": float((pl.R_hyb - pl.R_x1).abs().max()) if len(pl) else 0.0}
    # ---- 3. kriteria
    bk = res["backtest"]; pp = res["paper"]
    ck = {"bt_perbaikan>=+0.03R": bk["perbaikan_per_trade"] >= 0.03,
          "bt_hari_maks<=40%": bk["hari_maks_porsi"] is not None and bk["hari_maks_porsi"] <= 0.40,
          "paper_total_hyb>=x1": pp["total_hyb"] >= pp["total_x1"] - 1e-9,
          "mfe<3_identik": bk["mfe_lt3_selisih_abs_maks"] < 1e-9 and bk["lantai_tidak_aktif"]["selisih_abs_maks"] < 1e-9
                          and pp["lantai_tidak_aktif_selisih_abs_maks"] < 1e-9}
    res["cek"] = ck; res["LOLOS"] = all(ck.values())
    json.dump(res, open(OUT, "w"), indent=1, default=str); bt.to_pickle(os.path.join(LAB, "b4_bt.pkl"))
    print(json.dumps({k: v for k, v in res.items() if k != "paper"} | {"paper": {k: v for k, v in pp.items() if k != "lantai_aktif"}}, indent=1, default=str))

def main_sintetis():
    """Data buatan: (a) trade yang tidak pernah +3R harus identik dengan engine; (b) lantai mengunci +2R di +3R; (c) cocok engine."""
    n = 900; t = np.arange(n, dtype=np.int64) * M5; rng = np.random.default_rng(7); fails = 0
    for trial in range(300):
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.004, n))); o = np.r_[c[0], c[:-1]]
        h = np.maximum(o, c) * (1 + rng.uniform(0, 0.003, n)); l = np.minimum(o, c) * (1 - rng.uniform(0, 0.003, n))
        d = {"t": t, "o": o, "h": h, "l": l, "c": c}; i = 20; side = rng.choice([-1, 1])
        sl = (l[i - 11:i + 1].min() * 0.998) if side > 0 else (h[i - 11:i + 1].max() * 1.002)
        if not 0.003 <= (c[i] - sl) / c[i] * side <= 0.08: continue
        a = E.exit_sim(d, i, "close", c[i], sl, side, 0); x0 = exit_hybrid(d, i, c[i], sl, side, False); x1 = exit_hybrid(d, i, c[i], sl, side, True)
        if abs(a["R"] - x0["R"]) > 1e-12 or a["why"] != x0["why"] or a["exit_t"] != x0["exit_t"]: fails += 1; print("salinan beda", trial)
        if not x1["floor_hit"] and abs(x1["R"] - x0["R"]) > 1e-12: fails += 1; print("tanpa lantai tapi beda", trial)
        if x1["floor_hit"] and x1["why"] == "sl+":          # keluar di stop: R >= min(+2R kunci, R di open bar exit) - slippage
            j = int(x1["exit_t"] // M5) - 1; dist = (c[i] - sl) / c[i] * side; N = 1 / (dist + FEE2); ee = c[i] * (1 + side * SLIP)
            r_open = N * ((o[j] / ee - 1) * side) - N * FEE2
            if x1["R"] < min(2.0, r_open) - N * SLIP * 1.1: fails += 1; print("lantai aktif tapi R terlalu rendah", trial, x1["R"], r_open)
    print("uji acak selesai, gagal:", fails)

if __name__ == "__main__":
    if sys.argv[1] == "sintetis": main_sintetis()
    elif sys.argv[1] == "uji": main_uji(sys.argv[2])

"""PREREG_batch3 bagian 13 (deskriptif): jurnal paper Hunter Desember, exit dihitung ulang dengan X2 stepped lock.

  python3 b3_paper.py <path 2026-12.csv>   -> hasil/lab_b3_paper.json
Entry, SL awal, dan arah dari jurnal. Candle 5m publik Bitget. Kontrol penyelarasan: exit X1 v3 (lab_engine.exit_sim Dm=0)
dihitung ulang juga dan dibandingkan dengan R jurnal.
"""
import sys, json, os, numpy as np, pandas as pd
import bitget, lab_engine as E, lab_b3 as B

H, M5 = E.H, E.M5
d = pd.read_csv(sys.argv[1])
now = int(pd.Timestamp.utcnow().timestamp() * 1000) // M5 * M5
rows = []
for r in d.itertuples(index=False):
    side = 1 if r.arah == "long" else -1
    et = int((pd.Timestamp(f"{r.tanggal_wib} {r.jam_entry_wib}") - pd.Timedelta(hours=7)).timestamp() * 1000)
    df = bitget.candles(r.simbol, "5m", et - 300 * M5, min(et + 73 * H, now))
    if df.empty: rows.append({"simbol": r.simbol, "status": "data kosong"}); continue
    t = df.t.to_numpy(np.int64); o, h, l, c = (df[k].to_numpy(float) for k in "ohlc")
    i = int(np.searchsorted(t, et - M5))
    if i >= len(t) or t[i] != et - M5: rows.append({"simbol": r.simbol, "status": "bar entry tidak ketemu"}); continue
    full = t[-1] + M5 >= et + 72 * H
    ra = E.exit_sim({"t": t, "o": o, "h": h, "l": l, "c": c}, i, "close", float(r.entry), float(r.sl), side, 0)
    rb, xb, yb = B.exit_sim(t, o, h, l, c, np.zeros(len(t)), i, float(r.entry), float(r.sl), side, 2, 72)
    rows.append({"tanggal": r.tanggal_wib, "simbol": r.simbol, "arah": r.arah, "jam": r.jam_entry_wib, "akun": r.akun,
                 "R_jurnal": float(r.R), "mfe_jurnal": float(r.mfe_R), "c_bar_vs_entry_pct": round(100 * (c[i] / r.entry - 1), 3),
                 "R_X1_ulang": round(ra["R"], 3), "R_lock": round(float(rb), 3), "exit_lock_wib": str(pd.to_datetime(xb + 7 * H, unit="ms")),
                 "alasan_lock": B.WHY[int(yb)], "data_72j_lengkap": bool(full), "status": "ok"})
out = pd.DataFrame(rows); ok = out[out.status == "ok"]
grp = pd.cut(ok.mfe_jurnal, [-99, 1, 2, 3, 99], right=False, labels=["<1R", "1-2R", "2-3R", ">=3R"])
tab = ok.groupby(grp, observed=False).agg(trade=("R_jurnal", "size"), R_jurnal=("R_jurnal", "sum"), R_lock=("R_lock", "sum")).round(2).reset_index()
res = {"trade": int(len(out)), "ok": int(len(ok)), "gagal": out[out.status != "ok"][["simbol", "status"]].to_dict("records"),
       "selaras_X1": {"selisih_abs_median": round(float((ok.R_X1_ulang - ok.R_jurnal).abs().median()), 3),
                      "selisih_abs_gt_0.1": int(((ok.R_X1_ulang - ok.R_jurnal).abs() > 0.1).sum())},
       "total_R_jurnal": round(float(ok.R_jurnal.sum()), 2), "total_R_lock": round(float(ok.R_lock.sum()), 2),
       "exp_jurnal": round(float(ok.R_jurnal.mean()), 3), "exp_lock": round(float(ok.R_lock.mean()), 3),
       "lock_lebih_baik": int((ok.R_lock > ok.R_jurnal + 0.01).sum()), "lock_lebih_buruk": int((ok.R_lock < ok.R_jurnal - 0.01).sum()),
       "kelompok_mfe": tab.astype({"mfe_jurnal": str}).rename(columns={"mfe_jurnal": "kelompok"}).to_dict("records"),
       "belum_72j": int((~ok.data_72j_lengkap).sum()), "trade_list": ok.to_dict("records")}
json.dump(res, open(os.path.join(B.HERE, "hasil", "lab_b3_paper.json"), "w"), indent=1, default=str)
print({k: v for k, v in res.items() if k not in ("trade_list",)})

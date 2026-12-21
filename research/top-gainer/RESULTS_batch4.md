# Hasil Sebastian Lab — Batch 4

Pra-registrasi: `PREREG_batch4.md`, dikunci di commit `7b040dd` sebelum `uji`. Mesin `lab_b4.py`, dijalankan sekali → `hasil/lab_b4.json`. Jurnal paper: orca-journal `6100a47`. Backtest dan hitung ulang saja; produksi dan demo #1 tidak disentuh.

**H1:** demo #1 short, entry sama. Exit = maks(X1 sekarang, lantai kunci). Lantai: +3R → kunci +2R, +4R → +3R, lalu +1R per +1R.

## Vonis: LOLOS 4/4

| # | Kriteria | Ambang | Hasil | |
|---|---|---|---|---|
| 1 | Backtest: perbaikan per trade | ≥ +0,03R | **+0,0375R** (exp +0,103 → +0,140) | ✅ |
| 2 | Backtest: satu hari dari total perbaikan | ≤ 40% | **23,7%** (30 Okt 2025) | ✅ |
| 3 | Jurnal paper: total hybrid vs X1 | tidak lebih buruk | **−50,26R vs −53,87R** (+3,61R) | ✅ |
| 4 | Lantai tidak aktif: identik | selisih 0 | **0,0** (backtest 2.115 trade, paper 136 trade) | ✅ |

Cek mesin:
- Salinan X1 di `lab_b4.py` sama persis dengan `lab_engine.exit_sim` (selisih maks 0,0) dan dengan baseline A-short Batch 3 (selisih maks 0,0).
- Backtest: 0 error.
- Paper: X1 dihitung ulang vs R jurnal, median selisih 0,00R.

## 1. Backtest short (2.475 trade, Feb 2025 – Nov 2026)

| | Trade | Total X1 | Total hybrid | Perbaikan |
|---|---|---|---|---|
| Lantai aktif (MFE bersih ≥ 3R) | 360 | +994,8R | +1.087,5R | **+92,7R** |
| Lantai tidak aktif | 2.115 | identik | identik | 0 |
| **Semua** | 2.475 | +254,7R | +347,4R | **+92,7R (+0,0375R/trade)** |

Dari 360 trade lantai aktif:
- 178 lebih baik, 63 lebih buruk, 119 sama (median selisih 0).
- Rugi terbesar: lantai memotong runner. Contoh: GWEI 15 Jun 2026, X1 +13,85R → hybrid +3,82R (−10,0R); RIVER −3,9R; FARTCOIN −3,2R.

Per kuartal, perbaikan positif di **8/8 kuartal**:

| 2025Q1 | 2025Q2 | 2025Q3 | 2025Q4 | 2026Q1 | 2026Q2 | 2026Q3 | 2026Q4 |
|---|---|---|---|---|---|---|---|
| +3,9 | +2,9 | +7,1 | +42,0 | +25,1 | +8,3 | +3,2 | +0,1 |

**Konsentrasi (catatan jujur):**

| Hari | Trade | Perbaikan | Kumulatif |
|---|---|---|---|
| 30 Okt 2025 | 93 | +22,0R | 24% |
| 21 Nov 2025 | 79 | +18,9R | 44% |
| 2 Feb 2026 | 104 | +17,0R | 62% |
| 6 Jun 2026 | 130 | +15,6R | 79% |

- Empat hari crash menyumbang 79% perbaikan. Tanpa 5 hari teratas, perbaikan hanya +0,006R per trade.
- Artinya lantai bekerja seperti asuransi di hari crash: di hari biasa hampir tidak berubah, dan di hari crash mengunci banyak trade +3R sekaligus.
- Kriteria 2 (≤ 40% per hari) tetap lolos. Hari biasa tidak dirugikan: dari 65 hari yang berubah, 45 membaik dan 20 memburuk, tapi semua kuartal positif.

## 2. Jurnal paper Desember (141 trade)

| | Total R |
|---|---|
| Jurnal (aktual) | −54,66 |
| X1 dihitung ulang | −53,87 |
| Hybrid | **−50,26** |

Lantai aktif di 5 trade (semua 18 Des). Dua berubah, tiga sama:

| Simbol | MFE bersih | R X1 | R hybrid |
|---|---|---|---|
| APR | 7,84 | +3,44 | **+5,98** |
| XPIN | 7,15 | +2,67 | **+3,74** |
| H | 3,75 | +2,63 | +2,63 |
| XLM | 3,34 | +2,62 | +2,62 |
| MINA | 3,22 | +2,43 | +2,43 |

136 trade lainnya identik. Bandingkan dengan stepped lock Batch 3 di data yang sama: −69,75R. Lantai mulai +3R mempertahankan perlindungan trailing X1 di zona 1–3R.

## 3. Batasan

- **Bukan uji independen.** Ide ini lahir dari tabel MFE Batch 3, dan dua trade paper yang membuatnya lolos (APR, XPIN) sudah terlihat sebelumnya. Bukti out-of-sample yang sebenarnya hanya dari trade baru setelah 20 Des.
- Perbaikan kecil (+0,04R per trade) dan bertumpu pada hari crash.
- Sesekali lantai memotong runner besar (GWEI −10R).
- Hanya sisi short yang diuji (demo #1 long jarang trade).

## 4. Langkah berikut

Sesuai pra-registrasi: **diusulkan draft PR untuk exit demo #1**. PR belum dibuat, karena batch ini hanya backtest. Kalau disetujui:
- Ubah di `lib/hunter/engine.ts` (orca-journal): tambahkan lantai kunci ke trailing yang ada.
- Tes paritas: trade yang tidak pernah +3R harus identik dengan sekarang.
- Lewat branch dan draft PR; merge hanya dengan "yes" dari Nanda.
- Setelah live, pantau ≥ 50 trade baru: bandingkan R aktual dengan R X1 lama yang dihitung ulang (bayangan).

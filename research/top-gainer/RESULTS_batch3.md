# Hasil Sebastian Lab — Batch 3

Pra-registrasi: `PREREG_batch3.md`, dikunci di commit `dc8be0a` sebelum `uji`. Mesin `lab_b3.py`, dijalankan sekali → `hasil/lab_b3.json`. Cek paper (bagian 13): `b3_paper.py` → `hasil/lab_b3_paper.json`. Backtest saja; produksi dan demo #1 tidak disentuh.

## Ringkasan

| Kelompok | Baris uji | LOLOS | Catatan |
|---|---|---|---|
| Versi skor (L/S/LS × S6/S8 × ATR/TP2R/LOCK) | 24 | **0** | Semua 1/8 (hanya n ≥ 100). Exp −0,02 s/d −0,22R. |
| Modul crash (ATR/TP2R/LOCK) | 3 | **0** | Exp −0,04 s/d −0,13R, kalah dari koin acak. |
| Baseline demo #1 A (apa adanya) | 2 | **0** | Long 2/8, short 1/8. |
| Baseline demo #1 B (+ stepped lock) | 2 | **0** | Long 3/8, short 2/8. |

**Tidak ada yang lanjut ke demo bayangan.** Demo #1 tidak perlu diubah berdasarkan batch ini.

Tiga temuan utama:

1. **Skor 0–10 tidak punya edge.** Selisih vs kontrol koin acak hanya −0,04 s/d +0,07R per trade. Masalah utamanya biaya: SL 12 bar 5m median 1,7% (long) / 2,9% (short), jadi fee + slippage memakan 0,10–0,14R per trade. Sebelum biaya pun long masih −0,03 s/d −0,06R.
2. **Stepped lock bukan perbaikan yang terbukti.** Di backtest short (sisi yang sama dengan semua trade paper Desember) efeknya nol: +0,007R per trade. Di long naik +0,23R per trade, tapi hampir semuanya dari satu hari (17 Sep 2026). Di jurnal paper Desember, lock malah **lebih buruk 15,1R**.
3. **Baseline demo #1 rapuh.** Long: 17 Sep 2026 saja = +96R (A) dari total +33,8R. Tanpa 3 hari teratas, exp A −0,29R dan B −0,25R. Short: satu hari = 79% total R. Dengan batas 3 posisi, keduanya negatif.

## 1. Versi skor (24 baris)

| Versi | Trade | n | Win% | Exp | Total R | PF | Kontrol | Selisih | maxDD | Kuartal + | Lolos |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L-S6-ATR | long | 6243 | 41.3 | -0.174 | -1087.3 | 0.71 | -0.224 | +0.050 | 1089.1 | 0/8 | 1/8 |
| L-S6-TP2R | long | 5507 | 28.2 | -0.211 | -1160.2 | 0.72 | -0.263 | +0.052 | 1163.1 | 0/8 | 1/8 |
| L-S6-LOCK | long | 5297 | 28.1 | -0.210 | -1110.5 | 0.73 | -0.230 | +0.020 | 1112.0 | 0/8 | 1/8 |
| L-S8-ATR | long | 2097 | 41.3 | -0.180 | -377.8 | 0.71 | -0.183 | +0.003 | 382.0 | 0/8 | 1/8 |
| L-S8-TP2R | long | 1998 | 28.9 | -0.186 | -372.0 | 0.75 | -0.207 | +0.021 | 383.7 | 0/8 | 1/8 |
| L-S8-LOCK | long | 1958 | 28.7 | -0.198 | -387.4 | 0.74 | -0.164 | -0.034 | 389.3 | 1/8 | 1/8 |
| S-S6-ATR | short | 3568 | 46.3 | -0.062 | -221.8 | 0.89 | -0.104 | +0.042 | 271.5 | 2/8 | 1/8 |
| S-S6-TP2R | short | 2852 | 33.8 | -0.060 | -171.4 | 0.91 | -0.126 | +0.066 | 256.5 | 4/8 | 1/8 |
| S-S6-LOCK | short | 2577 | 34.3 | -0.021 | -53.1 | 0.97 | -0.078 | +0.057 | 181.6 | 3/8 | 1/8 |
| S-S8-ATR | short | 2521 | 45.5 | -0.081 | -203.5 | 0.86 | -0.058 | -0.023 | 223.2 | 1/8 | 1/8 |
| S-S8-TP2R | short | 2104 | 32.5 | -0.095 | -199.6 | 0.86 | -0.097 | +0.002 | 216.0 | 1/8 | 1/8 |
| S-S8-LOCK | short | 1918 | 33.0 | -0.058 | -110.7 | 0.92 | -0.024 | -0.034 | 136.0 | 2/8 | 1/8 |
| LS-S6-ATR | long | 3546 | 40.6 | -0.178 | -630.9 | 0.71 | -0.221 | +0.043 | 632.3 | 0/8 | 1/8 |
| LS-S6-ATR | short | 2141 | 45.8 | -0.068 | -145.0 | 0.88 | -0.095 | +0.027 | 182.8 | 2/8 | 1/8 |
| LS-S6-TP2R | long | 3047 | 28.0 | -0.221 | -672.5 | 0.71 | -0.254 | +0.033 | 677.5 | 0/8 | 1/8 |
| LS-S6-TP2R | short | 1720 | 33.1 | -0.078 | -134.4 | 0.89 | -0.118 | +0.040 | 177.2 | 3/8 | 1/8 |
| LS-S6-LOCK | long | 2880 | 27.7 | -0.207 | -595.7 | 0.73 | -0.215 | +0.008 | 608.3 | 0/8 | 1/8 |
| LS-S6-LOCK | short | 1540 | 34.0 | -0.019 | -29.6 | 0.97 | -0.062 | +0.043 | 119.8 | 3/8 | 1/8 |
| LS-S8-ATR | long | 1790 | 40.8 | -0.190 | -340.3 | 0.69 | -0.184 | -0.006 | 341.1 | 0/8 | 1/8 |
| LS-S8-ATR | short | 2054 | 45.7 | -0.064 | -131.2 | 0.89 | -0.058 | -0.006 | 152.0 | 2/8 | 1/8 |
| LS-S8-TP2R | long | 1686 | 28.6 | -0.194 | -327.7 | 0.74 | -0.213 | +0.019 | 330.0 | 0/8 | 1/8 |
| LS-S8-TP2R | short | 1683 | 31.8 | -0.111 | -186.6 | 0.84 | -0.097 | -0.014 | 202.2 | 1/8 | 1/8 |
| LS-S8-LOCK | long | 1642 | 28.3 | -0.212 | -348.1 | 0.72 | -0.172 | -0.040 | 353.0 | 1/8 | 1/8 |
| LS-S8-LOCK | short | 1525 | 32.0 | -0.063 | -96.6 | 0.91 | -0.024 | -0.039 | 122.9 | 2/8 | 1/8 |

Walk-forward (deskriptif, pilih versi terbaik dari kuartal-kuartal sebelumnya):

WF long: n 4725 exp -0.202 PF 0.68 total -956.0 maxDD 959.1; pilihan: 2025Q2 L-S8-ATR (-0.216), 2025Q3 L-S6-ATR (-0.176), 2025Q4 L-S6-ATR (-0.164), 2026Q1 L-S6-ATR (-0.223), 2026Q2 L-S8-TP2R (-0.208), 2026Q3 L-S6-ATR (-0.168), 2026Q4 L-S6-ATR (-0.325)
WF short: n 2381 exp -0.041 PF 0.94 total -96.7 maxDD 181.6; pilihan: 2025Q2 S-S6-LOCK (0.069), 2025Q3 S-S6-LOCK (-0.051), 2025Q4 S-S6-LOCK (-0.084), 2026Q1 S-S6-LOCK (-0.107), 2026Q2 S-S6-LOCK (-0.07), 2026Q3 S-S6-LOCK (-0.092), 2026Q4 S-S6-LOCK (0.178)

## 2. Baseline demo #1: A (X1 v3) vs B (stepped lock), entry sama, 72 jam

| Baseline | n | Win% | Exp | Total R | PF | Kontrol | Selisih | maxDD | Kuartal + | Hari maks | Bulan maks | Lolos | Batas 3 posisi (n / exp / total) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-long | 352 | 41.2 | +0.096 | 33.8 | 1.16 | -0.079 | +0.175 | 65.5 | 2/6 | 284% | 295% | 2/8 | 241 / -0.129 / -31.0 |
| B-long | 352 | 40.9 | +0.327 | 115.0 | 1.53 | +0.200 | +0.127 | 56.6 | 2/6 | 135% | 140% | 3/8 | 237 / +0.001 / 0.2 |
| A-short | 2475 | 43.6 | +0.103 | 254.7 | 1.17 | +0.068 | +0.035 | 132.7 | 4/8 | 79% | 46% | 1/8 | 1012 / -0.046 / -46.3 |
| B-short | 2475 | 38.5 | +0.110 | 272.0 | 1.17 | +0.090 | +0.020 | 148.1 | 5/8 | 87% | 60% | 2/8 | 966 / -0.089 / -86.2 |

- Long B lebih tinggi +0,23R per trade, tapi kontrol (koin acak dengan aturan demo yang sama) juga naik dari −0,08 ke +0,20R. Jadi lock membantu semua entry long di periode itu, bukan khusus kandidat Hunter.
- 17 Sep 2026: 59 trade long, A +96,1R, B +155,7R. Tanpa 3 hari teratas (269 trade): A −0,293R, B −0,247R per trade.
- B vs A per trade long: 84 lebih baik, 71 lebih buruk, 197 sama.

### MFE di backtest (MFE bersih sampai exit A)

**long** — 352 trade, MFE ≥ 2R: 111 (MFE rata-rata 3.37R; R terealisasi A 1.85 vs B 2.19)

| MFE (sampai exit A) | Trade | MFE rata | R/trade A | R/trade B | Total A | Total B |
|---|---|---|---|---|---|---|
| <1R | 170 | 0.289 | -1.052 | -1.052 | -178.8 | -178.8 |
| 1-2R | 71 | 1.56 | +0.108 | +0.720 | +7.6 | +51.1 |
| 2-3R | 58 | 2.375 | +1.222 | +1.552 | +70.9 | +90.0 |
| >=3R | 53 | 4.462 | +2.531 | +2.880 | +134.2 | +152.6 |

**short** — 2475 trade, MFE ≥ 2R: 734 (MFE rata-rata 3.52R; R terealisasi A 1.96 vs B 1.99)

| MFE (sampai exit A) | Trade | MFE rata | R/trade A | R/trade B | Total A | Total B |
|---|---|---|---|---|---|---|
| <1R | 1153 | 0.282 | -1.064 | -1.064 | -1226.4 | -1226.4 |
| 1-2R | 588 | 1.539 | +0.067 | +0.062 | +39.2 | +36.4 |
| 2-3R | 374 | 2.441 | +1.196 | +1.190 | +447.1 | +445.2 |
| >=3R | 360 | 4.636 | +2.763 | +2.824 | +994.8 | +1016.8 |

Kelompok 1–2R di long naik di B karena B tidak keluar di trailing swing +1,5R dan tetap jalan sampai 72 jam; sebagian lanjut naik. Di short (n 2.475) tidak ada bedanya.

## 3. Jurnal paper Desember (bagian 13, deskriptif)

141 trade (13–20 Des 2026, semua short; 11 demo1, 130 paper). Entry, SL, arah dari jurnal; exit dihitung ulang dari candle 5m publik Bitget. Penyelarasan: exit X1 v3 yang dihitung ulang sama dengan R jurnal (median selisih 0,00R; 1 dari 141 beda > 0,1R, PONSUSDT).

| MFE jurnal | Trade | R jurnal | R stepped lock |
|---|---|---|---|
| <1R | 72 | -77.28 | -77.28 |
| 1-2R | 45 | -11.86 | -26.05 |
| 2-3R | 19 | +20.68 | +17.02 |
| >=3R | 5 | +13.79 | +16.56 |
| **Total** | 141 | -54.66 | -69.75 |


- MFE ≥ 2R (24 trade): jurnal +34,5R, lock +33,6R. Hampir sama.
  - Lock menang besar di trade paling jauh: APR 3,44 → 5,98R, XPIN 2,67 → 3,74R, H 2,63 → 2,96R.
  - Lock kalah di trade MFE 2–3R: di situ lock hanya mengunci +1R, sedangkan trailing swing memberi 1,3–1,9R (CFG, POL, KAS, ETHW, ENS, ZETA, LA). PIXEL dan SOL tidak pernah mengunci karena MFE bersihnya < 2R (MFE jurnal dihitung sebelum fee), jadi kena SL penuh.
- MFE 1–2R (45 trade): jurnal −11,9R, lock −26,0R. Tanpa titik impas sebelum +2R, 36 dari 45 trade kena SL penuh.
- 37R "yang dikembalikan" di catatan 24 trade itu tidak bisa diambil dengan aturan ini. MFE adalah titik terbaik yang hanya terlihat sesudahnya.

## 4. Modul crash

| Crash | n | Win% | Exp | Total R | PF | Kontrol | Selisih | maxDD | Kuartal + | Lolos |
|---|---|---|---|---|---|---|---|---|---|---|
| crash-ATR | 240 | 47.9 | -0.056 | -13.4 | 0.89 | -0.027 | -0.029 | 26.2 | 2/7 | 1/8 |
| crash-TP2R | 240 | 35.8 | -0.043 | -10.4 | 0.93 | -0.015 | -0.028 | 31.3 | 2/7 | 1/8 |
| crash-LOCK | 240 | 35.8 | -0.126 | -30.2 | 0.8 | +0.065 | -0.191 | 39.6 | 2/7 | 1/8 |

80 pemicu, n 240. Semua negatif, kalah dari 3 koin acak di pemicu yang sama. Edge crash di Batch 2 (dua hari crash = 82% R) tidak muncul dengan aturan pemicu ini. Salah satu sebab yang tercatat sebelum kunci: jeda 24 jam membuat gelombang kedua di hari yang sama terlewat.

## 5. Kesimpulan dan langkah berikut

- Ke-24 versi skor, 3 crash, dan 4 baseline: **GAGAL**. Tidak ada yang masuk demo bayangan.
- Demo #1: biarkan apa adanya. Batch ini tidak membenarkan mengganti SL+ ke stepped lock.
- Kalau mau menguji ulang ide "naikkan SL+ di trade besar", calon Batch 4 (perlu pra-registrasi baru, **belum diuji**): trailing X1 v3 dan titik impas tetap dipakai, lalu ditambah lantai kunci mulai +3R (stop = maks(trailing, lantai)). Dengan begitu trade 1–3R tetap terlindungi seperti sekarang, dan hanya trade ≥ 3R (5 dari 141 di paper, 360 dari 2.475 di backtest short) yang terpengaruh. Uji di backtest + jurnal paper sekaligus.
- Catatan multiple testing: 31 baris uji; tidak ada yang mendekati lolos, jadi tidak ada risiko false positive di batch ini.

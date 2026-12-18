# Hasil Sebastian Lab — Batch 2

Pra-registrasi: `PREREG_batch2.md`, dikunci di commit `45e80d8` sebelum H1 dijalankan. Mesin: `lab_b2.py` (memakai `lab_engine.py` dan `lab_select.py` Batch 1 tanpa perubahan). Hasil mentah: `hasil/lab_b2.json`.
Data: 4 blok Batch 1 (Feb 2025 – Nov 2026), 654 hari: 372 hari rezim-bear (BTC 1D close < EMA50), 282 hari rezim-bull.

## Putusan

**H1 GAGAL (4 dari 7 kriteria).** Demo bayangan tidak dimulai.

Peringatan dari pra-registrasi tetap berlaku: semua blok sudah dilihat di Batch 1, jadi ini bukan uji out-of-sample.

## H1 — Short A0B0C0D1E1, hanya hari BTC 1D close < EMA50

| # | Kriteria | Ambang | Hasil | Status |
|---|---|---|---|---|
| 1 | n | ≥ 80 | 868 | LOLOS |
| 2 | Exp setelah fee | ≥ +0,15R | +0,433R | LOLOS |
| 3 | PF | ≥ 1,3 | 2,10 | LOLOS |
| 4 | Unggul dari kontrol | ≥ +0,15R | +0,358R (kontrol +0,075R, n 4456, 5 seed) | LOLOS |
| 5 | Max drawdown | ≤ 25R | 43,1R (30 Okt – 19 Nov 2025, 75 trade) | GAGAL |
| 6 | Bulan positif | ≥ 70% dari bulan dengan ≥ 10 trade | 9 dari 15 = 60% | GAGAL |
| 7 | Konsentrasi satu bulan | ≤ 40% total R | 41,2% (Juni 2026: +154,9R dari +376,1R) | GAGAL |

Ringkasan lain: win 63,0%, total +376,1R.

### Tabel bulanan H1

| Bulan | Trade | Exp | Total R | Dihitung (≥10 trade) |
|---|---|---|---|---|
| 2025-02 | 37 | −0,371 | −13,7 | ya, negatif |
| 2025-03 | 45 | +0,471 | +21,2 | ya, positif |
| 2025-04 | 11 | −0,458 | −5,0 | ya, negatif |
| 2025-06 | 2 | +0,838 | +1,7 | tidak |
| 2025-08 | 8 | −0,018 | −0,2 | tidak |
| 2025-09 | 13 | −0,029 | −0,4 | ya, negatif |
| 2025-10 | 94 | +0,318 | +29,9 | ya, positif |
| 2025-11 | 161 | +0,699 | +112,5 | ya, positif |
| 2025-12 | 35 | −0,249 | −8,7 | ya, negatif |
| 2026-01 | 17 | +0,571 | +9,7 | ya, positif |
| 2026-02 | 131 | +0,135 | +17,7 | ya, positif |
| 2026-03 | 78 | +0,457 | +35,6 | ya, positif |
| 2026-04 | 7 | +0,711 | +5,0 | tidak |
| 2026-05 | 16 | +1,187 | +19,0 | ya, positif |
| 2026-06 | 109 | +1,421 | +154,9 | ya, positif |
| 2026-07 | 24 | −0,125 | −3,0 | ya, negatif |
| 2026-08 | 11 | +0,161 | +1,8 | ya, positif |
| 2026-10 | 6 | −0,293 | −1,8 | tidak |
| 2026-11 | 63 | −0,000 | −0,0 | ya, negatif |

Bulan tanpa trade (Mei 2025, Jul 2025, Sep 2026) tidak muncul karena tidak ada hari rezim-bear atau tidak ada sinyal.

### Temuan utama: edge datang dari beberapa hari crash massal

Analisis deskriptif setelah uji (tidak mengubah putusan):

| Potongan | n | Exp | PF | maxDD | Total R |
|---|---|---|---|---|---|
| H1 lengkap | 868 | +0,433 | 2,10 | 43,1 | +376,1 |
| Tanpa Juni 2026 | 759 | +0,291 | 1,69 | 43,1 | +221,2 |
| Tanpa Juni 2026 dan Nov 2025 | 598 | +0,182 | 1,43 | 20,9 | +108,7 |
| Tanpa 2 hari (21 Nov 2025, 6 Jun 2026) | 732 | +0,091 | 1,20 | 59,1 | +66,3 |

- Dua hari saja, 21 Nov 2025 (67 trade, +159,4R) dan 6 Jun 2026 (69 trade, +150,4R), menyumbang 82% total R.
- 8 hari dengan ≥ 20 trade serentak menyumbang +414,7R dari 401 trade. Artinya **467 trade sisanya total −38,6R**.
- Median 2 trade per hari, maksimum 75 trade di satu hari. Di akun nyata, 67–75 posisi short sekaligus tidak realistis (batas posisi, margin, likuiditas). Jadi angka +0,433R adalah batas atas, bukan hasil yang bisa diulang.

Bacaan: filter BTC 1D < EMA50 memang membuang trade buruk (lihat pendamping rezim-bull di bawah), tapi tidak mengubah sifat dasarnya. Modul ini menang besar di hari crash pasar yang menjatuhkan puluhan alt sekaligus, dan rugi tipis di hari biasa.

## Pendamping 1 — versi short yang sama saat BTC 1D ≥ EMA50 (deskriptif)

| n | Win% | Exp | PF | maxDD | Total R | Kontrol exp | Selisih |
|---|---|---|---|---|---|---|---|
| 77 | 59,7 | −0,320 | 0,25 | 24,8 | −24,6 | +0,165 | −0,485 |

| Bulan | Trade | Exp | Total R |
|---|---|---|---|
| 2025-08 | 2 | −0,060 | −0,1 |
| 2026-05 | 70 | −0,315 | −22,1 |
| 2026-10 | 5 | −0,487 | −2,4 |

Hanya 77 trade karena filter bawaan versi (C0: BTC 4H < EMA200) sudah membuang sebagian besar hari bull. Filter 1D menambah exp dari sekitar +0,37R (tanpa filter, 945 trade) ke +0,43R, terutama dengan membuang Mei 2026.

## Pendamping 2 — Long Top Gainer Hunter K2A0B0C1D0, semua hari (deskriptif)

| n | Win% | Exp | PF | maxDD | Total R | Kontrol exp | Selisih |
|---|---|---|---|---|---|---|---|
| 2903 | 28,9 | −0,025 | 0,96 | 203,0 | −73,3 | −0,167 | +0,142 |

| Bulan | Trade | Exp | Total R |
|---|---|---|---|
| 2025-02 | 27 | −0,213 | −5,7 |
| 2025-03 | 42 | −0,366 | −15,4 |
| 2025-04 | 165 | +0,039 | +6,5 |
| 2025-05 | 294 | −0,041 | −12,2 |
| 2025-06 | 256 | −0,179 | −45,8 |
| 2025-07 | 297 | +0,281 | +83,4 |
| 2025-08 | 127 | −0,052 | −6,6 |
| 2025-09 | 81 | +0,016 | +1,3 |
| 2025-10 | 133 | −0,347 | −46,1 |
| 2025-12 | 5 | −0,421 | −2,1 |
| 2026-01 | 171 | −0,039 | −6,7 |
| 2026-03 | 104 | −0,313 | −32,6 |
| 2026-04 | 222 | +0,154 | +34,2 |
| 2026-05 | 173 | −0,134 | −23,2 |
| 2026-07 | 157 | −0,220 | −34,6 |
| 2026-08 | 192 | +0,046 | +8,8 |
| 2026-09 | 274 | +0,252 | +69,1 |
| 2026-10 | 176 | −0,238 | −41,8 |
| 2026-11 | 7 | −0,554 | −3,9 |

Positif di 6 dari 19 bulan. Memilih top gainer jauh lebih baik dari koin acak (+0,14R per trade), tapi tetap rugi tipis setelah fee. Bulan kuatnya (Jul 2025, Apr 2026, Sep 2026) adalah bulan alt-season, bulan lainnya habis oleh SL.

## Jejak commit

| Tahap | Commit |
|---|---|
| Pra-registrasi + mesin dikunci | `45e80d8` |
| Hasil H1 + pendamping + laporan ini | lihat commit berikutnya di branch `claude/vertus-volatility-detection-2gvv8i` |

## Usulan (butuh pra-registrasi baru, bukan tuning Batch 2)

1. **Uji realisme posisi untuk short:** versi yang sama dengan batas posisi serentak (misalnya maks 2–3 posisi, urut berdasarkan waktu sinyal). Ini akan menunjukkan berapa yang tersisa dari edge kalau tidak bisa membuka 70 short di hari crash.
2. **Ubah pertanyaannya jadi detektor hari crash:** kalau edge-nya ada di hari ketika puluhan alt jatuh bersama, yang perlu diuji adalah sinyal "hari crash" di level pasar (breadth, BTC 1D), lalu short 1–3 koin terlemah, bukan short setiap kandidat.

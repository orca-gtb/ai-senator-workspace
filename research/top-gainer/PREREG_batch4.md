# Pra-registrasi Sebastian Lab — Batch 4

STATUS: DIKUNCI — 21 Des 2026, sebelum `lab_b4.py uji` dijalankan. Hanya cek sintetis yang sudah jalan (tanpa data pasar).

Diminta Nanda 21 Des 2026 (lanjutan saran di RESULTS_batch3.md bagian 5). Backtest dan hitung ulang jurnal paper saja: tidak menyentuh produksi Sebastian atau demo #1. Ambang dan definisi di bawah tidak boleh diubah setelah hasil terlihat. Mesin: `lab_b4.py` (memakai `lab_engine.py` dan `lab_b3.py` tanpa perubahan). Detail yang tidak disebut di permintaan ditandai **[definisi]**.

## 1. Hipotesis tunggal (H1)

Hunter demo #1, sisi short, entry sama persis. Exit = maks(exit X1 sekarang, lantai kunci):

- **X1 sekarang** = `lab_engine.exit_sim` Dm=0 (PREREG_v3): SL awal tetap; mulai keuntungan bersih +1,5R, SL ikut swing fraktal-3 dengan lantai titik impas; hold 72 jam.
- **Lantai kunci:** keuntungan bersih maksimum +3R → stop dikunci +2R; +4R → +3R; tiap +1R utuh berikutnya lantai naik +1R. Stop = yang lebih ketat antara stop X1 dan lantai.
- **[definisi]** Keuntungan bersih = R setelah fee pulang-pergi, sebelum slippage exit, diukur dari high/low bar 5m (sama dengan pemicu trailing X1). Level harga kunci L R = harga entry × (1 ± (L + N × fee)/N), rumus yang sama dengan TP 2R. Lantai berlaku mulai bar berikutnya dan tidak pernah turun. Kalau bar berikutnya dibuka melewati lantai, exit di harga open (sama seperti SL).
- Trade yang tidak pernah mencapai +3R bersih harus menghasilkan exit **identik** dengan X1 sekarang.

## 2. Data

1. **Backtest short:** trade baseline A-short Batch 3, n 2.475 (1 Feb 2025 – 30 Nov 2026, kandidat daftar short, BTC 4H < EMA200, T1 + S0, SL B0, tanpa batas posisi). Data 5m dan entry sama dengan Batch 3.
2. **Jurnal paper:** `journal/hunter/2026-12.csv` di orca-journal commit `6100a47` (branch `hunter-journal`), 141 trade 13–20 Des 2026. Entry, SL awal, dan arah dari jurnal; candle 5m publik Bitget; penyelarasan sama dengan cek Batch 3. **[definisi]** Pembanding utama = X1 yang dihitung ulang dari candle yang sama (bukan R jurnal), supaya beda hanya dari lantai; R jurnal ikut dilaporkan.

## 3. Kelompok laporan **[definisi]**

- **Lantai aktif** = trade yang keuntungan bersih maksimumnya mencapai +3R sebelum exit X1-nya (= MFE bersih ≥ 3R). R yang diselamatkan dilaporkan di sini.
- **Lantai tidak aktif** = semua trade lain. Kode memeriksa selisih |R hybrid − R X1| < 1e-9 untuk setiap trade ini.
- MFE di jurnal dihitung kotor (sebelum fee). Di sini pengelompokan pakai MFE bersih.

## 4. Kriteria LOLOS (semua wajib)

| # | Kriteria | Ambang |
|---|---|---|
| 1 | Backtest: perbaikan exp hybrid − X1, per trade (semua 2.475 trade) | ≥ +0,03R |
| 2 | Backtest: satu hari (tanggal entry WIB) dari total perbaikan | ≤ 40% (otomatis gagal jika total perbaikan ≤ 0) |
| 3 | Jurnal paper Desember: total R hybrid vs X1 dihitung ulang | tidak lebih buruk (≥) |
| 4 | Trade lantai tidak aktif (backtest + paper) | identik |

Jika LOLOS: diusulkan draft PR untuk exit demo #1; merge hanya dengan "yes" dari Nanda. Jika GAGAL: demo #1 tetap.

## 5. Cek mekanik sebelum kunci (tanpa data pasar)

`python3 lab_b4.py sintetis`: 300 jalur acak + 1 kasus terarah.
- Salinan X1 di `lab_b4.py` identik dengan `lab_engine.exit_sim` (R, alasan, waktu exit).
- Trade tanpa lantai identik.
- Exit di lantai ≥ min(+2R, R di open bar exit) − slippage.
- Kasus terarah: short ke +4,4R lalu berbalik ke SL → X1 −1,09R, hybrid +2,96R.

## 6. Risiko yang dicatat sebelum uji

- **Bukan uji independen.** Ide ini muncul dari tabel MFE Batch 3 di data yang sama: 360 dari 2.475 trade short punya MFE bersih ≥ 3R (MFE sampai exit X1). Di jurnal paper, 5 trade punya MFE kotor ≥ 3R (APR, XPIN, H, XLM, MINA), dan hasil stepped lock untuk mereka sudah terlihat di Batch 3.
- **Pemicu lantai mudah tercapai di SL sempit.** Kriteria 1 bisa lolos dari banyak perbaikan kecil di hari crash. Kriteria 2 menjaga konsentrasi itu.
- **Lantai bisa merugikan.** Lantai bisa memotong trade yang nantinya ditrailing lebih jauh oleh X1 (exit lebih awal). Karena itu perbaikan dihitung bersih per trade, termasuk trade yang lebih buruk.

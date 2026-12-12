# Pra-registrasi v4: batas posisi bersamaan + varian exit (modul SHORT-bear)
Dikunci 2026-12-12, SEBELUM simulasi apa pun di bawah ini. Ditulis Claude atas persetujuan Nanda (12 Des 2026:
"Tambahkan" untuk scorecard R, backtest batas 2 posisi, riset exit ke arah 3R). Skrip: `v4_cap_exit.py`.

## Basis (tidak berubah)
Modul SHORT PREREG_v3: T1 + S0, gerbang BTC 4H < EMA200, entry setelah bar kandidat tutup (t0h=1, bebas lookahead),
universe crypto saja (tanpa RWA, D28), fee 0.06% per sisi + slippage 0.05%, SL awal max(high 12 bar, EMA200) +0.2%.

## Bagian A — batas posisi bersamaan (deskriptif, bukan lolos/gagal)
Pertanyaan: berapa R per hari yang realistis kalau Nanda eksekusi manual dengan batas posisi terbuka?
- Data: trade X1 di 4 periode yang sudah ada (v3 Feb–Apr, oos, fresh, disc).
- Aturan: trade diurut waktu entry (seri: simbol A–Z). Trade diambil hanya bila posisi terbuka < batas saat entry.
  Posisi terbuka = entry_t <= t < exit_t.
- Batas yang dilaporkan: 1, 2, 3, 5, tanpa batas. Batas 2 = aturan Fase 3 (plans/sebastian-crypto.md).
- Dilaporkan per periode: n diambil, win%, exp, PF, maxDD, total R, **R per hari = total R / 75 hari**.
- Tidak ada parameter yang dipilih dari hasil ini.

## Bagian B — varian exit (uji lolos/gagal)
Tujuan: menaikkan rata-rata menang dari ±1.4R ke arah 3R tanpa merusak expectancy.

| Kode | SL+ mulai aktif | Pivot swing (bar 5m tiap sisi) | Catatan |
|---|---|---|---|
| X1 | +1.5R | 3 | Basis v3 (pembanding) |
| X2 | +2.0R | 3 | |
| X3 | +3.0R | 3 | |
| X4 | +1.5R | 9 | ≈ swing 15m |
| X5 | +2.0R | 9 | |
Batas tahan 72 jam, tanpa TP, untuk semua varian.

**Pemilihan (in-sample = 4 periode lama digabung):** varian dengan expectancy tertinggi di antara X2–X5 yang
rata-rata menangnya ≥ 2.0R. Bila tidak ada yang memenuhi rata-rata menang ≥ 2.0R → bagian B dinyatakan GAGAL tanpa uji.

**Periode uji (belum pernah disentuh):** blok 75 hari tepat sebelum periode v3 (`BLOK v4 = 4`, ±29 Nov 2025 – 12 Feb 2026).
Dijalankan SEKALI.

**Ambang lolos varian terpilih di periode uji (semua wajib):**
n ≥ 60 · exp > +0.10R · PF ≥ 1.2 · maxDD ≤ 20R · total tanpa top-3 > 0 · exp > kontrol acak ·
exp ≥ exp X1 di periode yang sama · rata-rata menang ≥ 2.0R.
n 30–59 dengan semua cek lain lolos = INDIKATIF (boleh paper, bukan uang). n < 30 = belum cukup data.

## Catatan kejujuran
- Periode uji bisa didominasi BTC bull → modul short jarang aktif → n kecil. Dicatat sekarang, tidak diubah sesudahnya.
- Universe = kontrak yang masih listing hari ini (bias survivor), sama seperti v0–v3.
- Ambang tidak boleh disusun ulang setelah melihat hasil.

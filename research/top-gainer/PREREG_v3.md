# Pra-registrasi backtest: Orca v3 (koreksi Nanda 10 Des 2026)
Dikunci 2026-12-10, SEBELUM simulasi periode uji v3. Dasar: koreksi Nanda (PEMAHAMAN_METODE.md bagian J) dan bedah komponen
`explore/diag_core.py` di 225 hari in-sample (Apr–Des 2026).

## Temuan in-sample yang mendasari (parameter squeeze TETAP: G 1.5%, P 40, V 2.0 — tidak dioptimasi)
| Komponen | Efek pada long (exp R) |
|---|---|
| Long saat BTC bear (4H < EMA200) | −0.07 s/d −0.19 di SEMUA varian → kebocoran terbesar |
| Setup S1 "cross EMA sekali setelah tren panjang" (koreksi G5) | BTC bull: +0.06/+0.12 → **+0.26/+0.45**; kontrol tidak membaik |
| Exit tanpa cross, SL+ ke swing low (koreksi G5/G3) | +0.01 s/d +0.05 (exit cross jarang terpicu, bukan bocor utama) |
| Pemicu candle akumulasi T1 (koreksi E1) vs tembus BB T0 | long: T0 lebih baik (+0.45 vs +0.26); short: T1 lebih baik (+0.21 vs +0.15) |

## Aturan v3
Kandidat, data, biaya, SL awal, sizing: sama dengan v1 (kandidat 06:00 WIB gerak ≥2%; versi 24h% belum diuji karena butuh data kontinu).
- **S1 (setup):** EMA21/EMA200 5m cross ≤ 24 jam sebelum entry, tanpa cross ulang sejak itu, dan sebelum cross EMA21 berada di sisi
  berlawanan ≥ 120 bar (10 jam) = "cross sekali setelah tren panjang".
- **Squeeze:** jarak EMA21–EMA200 ≤ 1.5%, lebar BB(21,1.5) bar sebelumnya ≤ persentil 40 (12 jam), sentuh EMA21 dalam 6 bar.
- **T0 (pemicu):** candle searah, close tembus BB, volume ≥ 2× rata-rata 20 bar.
- **T1 (pemicu):** candle searah, close di sisi benar EMA21, badan 0.2–1.0 × ATR14 (pendek–sedang), volume ≥ 2× rata-rata.
- **X1 (exit):** tanpa exit cross. SL+ aktif di ≥ +1.5R (≈ 50% ROE pada struktur margin 3× risiko), digeser ke swing low/high 5m
  terkonfirmasi (fraktal 3 bar) ±0.2%, minimal impas+biaya. Batas 72 jam. Tidak ada take profit.
- **Gerbang arah (koreksi A3):** long hanya saat BTC 4H > EMA200; short hanya saat BTC 4H < EMA200.

## Pilihan (aturan: exp in-sample tertinggi per arah di antara 8 varian, setelah gerbang BTC)
| Arah | Varian | In-sample n | Exp | PF | maxDD | Kontrol exp |
|---|---|---|---|---|---|---|
| LONG | T0 + S1 + X1 | 198 | +0.446 | 1.94 | 22.3 | −0.055 |
| SHORT | T1 + S0 + X1 | 1044 | +0.210 | 1.37 | 80.0 | −0.110 |
Sekunder (tidak menentukan): LONG T1 + S1 + X1 (pemicu versi Nanda), in-sample +0.262, n 140.

## Periode uji (belum pernah disimulasikan)
±12 Feb – 27 Apr 2026 (75 hari). BTC: Feb–Mar sideways/sedikit bear (0–63% bull per dekade), April bull. Total ±41% waktu bull.
Dijalankan SEKALI.

## Ambang (sama dengan v1/v2, per arah)
n ≥ 60 · exp > +0.10R · PF ≥ 1.2 · maxDD ≤ 20R · total tanpa top-3 > 0 · exp > kontrol (aturan + gerbang sama).
Tambahan dicatat sebelum uji: karena long hanya aktif saat BTC bull (±41% periode), n long diperkirakan 30–60.
**n 30–59 dengan semua cek lain lolos = "INDIKATIF"** → boleh lanjut ke paper trading forward, BUKAN uang sungguhan.
n < 30 = "belum cukup data".

## Catatan kejujuran
- Periode Apr–Jul sudah dipakai uji v2 lalu dipakai lagi di bedah komponen → kini in-sample.
- maxDD short in-sample 80R di 225 hari → kemungkinan gagal di cek maxDD; dicatat sekarang, tidak diubah sesudahnya.

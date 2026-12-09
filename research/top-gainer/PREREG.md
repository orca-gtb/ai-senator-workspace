# Pra-registrasi backtest: Orca Top Gainer Hunter v0
Dikunci 2026-12-10, SEBELUM melihat hasil apa pun. Perubahan sesudah ini wajib dicatat sebagai versi baru + alasannya.

## Data
- Bitget USDT-M perpetual, semua simbol (crypto + saham/ETF tokenized), API publik.
- Periode: 75 hari terakhir. **Discovery** = 50 hari pertama, **Validasi** = 25 hari terakhir (tidak disentuh saat analisa faktor).
- Simbol wajib punya ≥ 35 hari riwayat sebelum hari uji (EMA200 4H butuh ±33 hari). Listing baru = dikecualikan (sesuai metode).

## Pemicu kandidat (as-of, tanpa melihat masa depan)
- Jendela: 06:00–06:50 WIB (23:00–23:50 UTC).
- Pra-filter murah: candle 1H 23:00 UTC punya (high−open)/open ≥ 2%.
- Pemicu tepat (1m): ada bar i di jendela dengan base = open[i], high dalam 3 menit ≥ base×1.01 DAN high dalam 15 menit ≥ base×1.02. Waktu pemicu = menit saat +2% tercapai.
- Hindari "sudah terlalu tinggi": RSI14 4H (bar selesai terakhir) ≥ 80 → dilewati.

## Entry (v0 = versi dasar, sengaja sederhana)
- Setelah pemicu, cari bar 5m pertama (sampai 23:00 WIB hari itu) yang: close > EMA21(5m), EMA21(5m) > EMA200(5m), dan bar sebelumnya low ≤ EMA21(5m) (= koreksi ke EMA21 lalu kembali naik; inti "squeeze": EMA21 tidak menembus EMA200).
- Entry di close bar itu. Long saja.

## Risiko & ukuran
- SL awal = low terendah 6 bar 5m terakhir (±30 menit) − 0.2% ruang napas. Jarak SL wajib 0.3%–8%, di luar itu dilewati.
- Risiko $1, margin $3, leverage = 1 / (3 × (jarak_SL + 0.12%)).
- Fee taker 0.06%/sisi + slippage 0.05%/sisi atas nilai posisi. Funding diabaikan (dicatat sebagai keterbatasan).

## SL+ & exit (let profit run, tanpa TP)
- Mulai trailing saat profit ≥ 1.5R (= ±50% ROE pada margin $3 / risiko $1, aturan Nanda).
- SL+ = max(SL sekarang, entry + biaya, low terendah 12 bar 5m terakhir).
- Exit "lelah" tambahan: EMA21(15m) menembus ke bawah EMA200(15m).
- Batas tahan data: 72 jam (sisa posisi ditutup di harga pasar, dicatat terpisah).

## Metrik & ambang lolos (gaya "berburu ledakan": winrate rendah wajar)
| Metrik | Ambang lolos |
|---|---|
| Jumlah trade (total) | ≥ 100 (kurang dari ini = "belum cukup data", bukan lolos/gagal) |
| Expectancy setelah biaya | > +0.15R per trade |
| Profit factor | ≥ 1.3 |
| Max drawdown | ≤ 20R |
| Validasi (25 hari terakhir) | expectancy > 0 |
| Ketergantungan | tanpa 3 trade terbaik, total tetap > 0 |

## Pembanding (kontrol)
- Aturan entry/exit yang sama diterapkan ke simbol acak yang TIDAK memicu, di jam yang sama. Metode harus lebih baik dari kontrol, kalau tidak berarti pemicu "1%→2%" tidak menambah nilai.

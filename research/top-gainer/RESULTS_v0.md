# Hasil Backtest v0 — Orca Top Gainer Hunter (9 Des 2026)

Aturan: `PREREG.md` (v0). Data Bitget USDT-M, 922 simbol, 75 hari (≈ 24 Sep – 8 Des 2026).
Fee taker 0.06% + slippage 0.05% per sisi. Risiko 1R per trade.

## Verdict: **GAGAL** (5 dari 7 syarat gagal)

| | n | win% | exp_R | total_R | PF | maxDD_R | tanpa top3 | best_R |
|---|---|---|---|---|---|---|---|---|
| Metode (semua) | 762 | 24.1 | -0.297 | -226.6 | 0.59 | 232.1 | -250.9 | 9.7 |
| Metode discovery (hari 1-50) | 384 | 27.9 | -0.193 | -74.1 | 0.71 | 84.3 | -90.7 | 6.4 |
| Metode validasi (hari 51-75) | 378 | 20.4 | -0.403 | -152.5 | 0.49 | 160.2 | -176.8 | 9.7 |
| Kontrol acak | 1945 | 24.5 | -0.365 | -709.4 | 0.54 | 714.7 | -740.1 | 11.9 |

| Syarat | Hasil |
|---|---|
| n ≥ 100 | LOLOS |
| expectancy > 0.15R | GAGAL |
| PF ≥ 1.3 | GAGAL |
| maxDD ≤ 20R | GAGAL |
| validasi expectancy > 0 | GAGAL |
| tanpa top3 > 0 | GAGAL |
| metode > kontrol | LOLOS (tipis: -0.30 vs -0.37) |

Funnel: 2513 kandidat → 1523 tanpa pemicu 1m, 65 skip RSI4H≥80, 163 tanpa entry, **762 trade** (~10/hari).
Exit: SL 509, SL+ 242, lelah 10, data habis 1.

## Diagnosis (eksplorasi, BUKAN uji resmi)

1. **Kebocoran ada di entry/seleksi, bukan exit.** Trailing lebih longgar (36 bar 5m, EMA21 15m) dan tanpa trail semuanya LEBIH buruk dari v0 (`explore/explore.py`).
2. **Seleksi mekanis hampir tidak lebih baik dari acak.** 56% trade terjadi di koin yang dalam 24 jam naik < 10% (exp -0.59R). Koin yang benar-benar pump ≥ 20% → exp +0.2 s/d +0.3R (tapi itu info masa depan).
3. **Filter RSI multi-TF ("jackpot") belum ada di v0.** RSI 4H 55-65: exp -0.05R (n=135); RSI 4H < 45: exp -0.47R (n=338, 44% trade).
4. **Timing:** entry 0-1 jam setelah 06:00 WIB paling ringan (-0.11R); 1-8 jam paling buruk.
5. **Rezim:** November (BTC turun tajam) -0.37R/trade; long-only di pasar turun.
6. Biaya fee+slip median 0.15R per trade (SL median 1.5%).

## Kesimpulan jujur

Yang gagal adalah **terjemahan mekanis v0**, belum tentu metode Nanda. Bot v0 ambil ~10 trade/hari;
Nanda memilih 1-2. Pembeda itu (cara memilih) yang belum tertangkap aturan.

## Langkah berikut (v1)

- Tambah filter RSI multi-TF + aturan pemilihan kandidat dari Nanda.
- PREREG v1 dikunci SEBELUM dijalankan.
- Validasi v1 di periode **baru** (data sebelum 24 Sep 2026), karena 75 hari ini sudah "terlihat".

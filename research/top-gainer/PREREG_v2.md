# Pra-registrasi backtest: Orca Squeeze Combo v2 (+ filter rezim BTC)
Dikunci 2026-12-10, SEBELUM simulasi periode uji v2 dijalankan. Dasar: RESULTS_v1.md (hasil v1 mengikuti rezim BTC: long menang
saat bull, short menang saat bear, di dua periode berlawanan).

## Perubahan dari v1 (satu saja)
**Filter rezim BTC**: entry long hanya jika close BTCUSDT 4H > EMA200 4H; short hanya jika close < EMA200.
Dipakai bar 4H terakhir yang SUDAH selesai saat close bar pemicu (tanpa melihat masa depan). Aturan dihitung di `regime.py`.
Selain itu SEMUA aturan v1 sama: kandidat 06:00 WIB, entry 5m squeeze combo, SL, sizing, biaya, trailing, exit lelah, batas 72 jam.

## Periode
- **In-sample (kalibrasi, sudah dilihat)** = discovery v1 + uji segar v1 = ±11 Jul – 8 Des 2026 (150 hari; BTC bull lalu bear).
- **Uji v2 (penentu, belum pernah disimulasikan)** = 75 hari sebelum uji segar v1 = ±27 Apr – 10 Jul 2026
  (BTC: Mei sideways ±56% waktu bull, Juni bear, awal Juli campuran). Dijalankan SEKALI.

## Kombinasi terpilih (dari in-sample, aturan pemilihan sama dengan v1: exp tertinggi dengan n ≥ 60, setelah filter BTC)
| Arah | G | P | V | A | RS | In-sample n | Exp | PF | maxDD | Kontrol exp |
|---|---|---|---|---|---|---|---|---|---|---|
| LONG | 1.5% | 20 | 2.5 | bebas | hidup | 309 | +0.296 | 1.56 | 24.4 | −0.079 |
| SHORT | 1.5% | 20 | 1.5 | ≤6 jam | hidup | 169 | +0.314 | 1.63 | 11.4 | −0.325 |

Catatan kejujuran in-sample (dicatat sebelum uji):
- Long in-sample berasal terutama dari periode Jul–Sep (bull); kantong bull di Okt (periode discovery) exp −0.13 (n 69).
- Short in-sample berasal terutama dari Okt–Des (bear); kantong bear di Jul–Sep exp ±0 (n 25).
- Jadi filter 4H belum tentu menangkap rezim "kecil". Uji ini menjawab apakah filter tetap berguna di pasar campuran.
- Batas maksimal 3 entry/hari diuji di in-sample dan **ditolak** (menghapus edge long). Tidak dipakai.

## Ambang LOLOS (sama persis dengan v1, per arah, di periode uji v2)
| Metrik | Ambang |
|---|---|
| n | ≥ 60 (kurang = "belum cukup data", bukan lolos) |
| Expectancy setelah biaya | > +0.10R |
| Profit factor | ≥ 1.2 |
| Max drawdown | ≤ 20R |
| Tanpa 3 trade terbaik | total > 0 |
| Lawan kontrol (koin acak, aturan + filter BTC sama) | expectancy metode > kontrol |

## Laporan sekunder (TIDAK menentukan vonis)
- Varian C: filter BTC + trend 4H koin itu sendiri searah (close 4H koin vs EMA200 4H).
- v1 tanpa filter dengan kombinasi yang sama (untuk mengukur nilai tambah filter).
- Rincian per bulan dan per rezim.

## Jika lolos / gagal
- Lolos satu arah → arah itu masuk Fase 2 (paper trading forward, Sebastian kirim sinyal, tanpa uang).
- Gagal → tidak ada sinyal live. Langkah berikut ditentukan dari data, diuji lagi di periode/forward baru.

# RESULTS v3 — koreksi Nanda (cross sekali, gerbang BTC, exit swing)

Pra-registrasi: `PREREG_v3.md`. Periode uji ±12 Feb – 27 Apr 2026 (belum pernah disentuh), dijalankan **sekali**.
BTC: Feb–Mar sideways di bawah EMA200 4H, April bull (±41% waktu bull).

## Vonis
| Arah | Varian | n | Win% | Exp | PF | maxDD | Tanpa top-3 | Kontrol exp | Cek | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|
| LONG | T0 + S1 + X1, BTC bull | 68 | 26.5 | **−0.311** | 0.58 | 39.2 | −31.0 | −0.145 | 1/6 | **GAGAL** |
| SHORT | T1 + S0 + X1, BTC bear | 455 | 56.0 | **+0.366** | **1.78** | **21.3** ✗ | **+152.1** | −0.144 | **5/6** | **GAGAL tipis** (maxDD 21.3 > 20) |
| LONG sekunder | T1 + S1 + X1 (pemicu Nanda) | 44 | 27.3 | −0.282 | 0.64 | 21.9 | −25.1 | +0.204 | 0/6 | GAGAL |

Sesuai aturan yang dikunci, short dinyatakan GAGAL karena maxDD melewati 20R sebesar 1.3R. Ambang tidak diubah.

## Short per bulan
| Bulan | n | Exp | Total R |
|---|---|---|---|
| Feb | 187 | +0.37 | +68.4 |
| Mar | 247 | +0.39 | +96.2 |
| Apr | 21 | +0.10 | +2.1 |

## Rekam jejak modul SHORT (T1, gerbang BTC bear, exit swing) di semua periode
| Periode | Status | Exp |
|---|---|---|
| Sep–Des 2026 | in-sample | +0.33 |
| Apr–Jul 2026 | in-sample (bekas uji v2) | +0.16 |
| Jul–Sep 2026 (kantong bear pendek) | in-sample | −0.09 |
| **Feb–Apr 2026** | **uji bersih** | **+0.37** |
Selalu mengalahkan kontrol acak. Satu-satunya komponen yang positif di periode uji bersih.

## Modul LONG
- Edge long in-sample (+0.45 saat BTC bull) **tidak muncul** di periode uji: April (BTC bull) −0.37/trade.
- Kesimpulan: long versi mesin (kandidat "gerak ≥2% jam 06:00" + squeeze 5m) tidak punya edge yang stabil. Edge long Jul–Sep
  kemungkinan efek rally altcoin musiman.
- Bagian metode long yang BELUM diuji: kandidat versi 24h% + konteks 1D/7D (koreksi B2), aliran uang (B7).

## Keputusan berikut (diusulkan)
1. Modul SHORT-bear → **paper trading forward** (tanpa uang), karena hampir lolos dan BTC saat ini (Des 2026) bear.
2. Modul LONG → tidak ada sinyal. Uji ulang hanya setelah kandidat versi 24h% dibangun (butuh data 5m kontinu).

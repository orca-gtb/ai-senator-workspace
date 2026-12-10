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

## ADENDUM (10 Des 2026): cacat lookahead ditemukan & dikoreksi
Sejak v0, jendela entry dimulai saat bar kandidat (23:00 UTC = 06:00 WIB) **dibuka**, padahal syarat kandidat (gerak ≥2% di bar itu)
baru pasti saat bar **tutup** (07:00 WIB). Entry di dalam jam itu memakai informasi masa depan. Perbaikan: entry hanya bila close bar
pemicu > T + 1 jam (`diag_core.entries(t0h=1)`, dan engine live `orca-journal/lib/hunter/engine.ts`).

Dampak (modul SHORT T1+S0+X1, gerbang BTC bear):
| Periode | Semua entry (lama) | Entry bocor (di jam kandidat) | **Bersih (setelah koreksi)** |
|---|---|---|---|
| Feb–Apr (uji v3) | +0.366 (n 455) | +0.709 (n 30) | **+0.342 (n 425), PF 1.72, maxDD 23.7** → tetap 5/6, gagal di maxDD |
| Apr–Jul | +0.156 (n 547) | +0.739 (n 94) | **+0.035 (n 453)**, maxDD 79.9 |
| Sep–Des | +0.329 (n 426) | +0.928 (n 39) | **+0.269 (n 387)** |
| Jul–Sep (kantong bear) | −0.089 (n 71) | +0.572 (n 3) | **−0.118 (n 68)** |

LONG v3 bersih: −0.603 (n 59). Long in-sample (BTC bull, S1) bersih: +0.343 (n 155) vs +0.82 untuk entry bocor (n 43).
Kesimpulan: edge short tetap ada di 2 dari 4 periode secara kuat, datar di 1, negatif di 1 → **rentan rezim**, bukan edge stabil.
Status tetap: GAGAL tipis; layak paper trading forward, bukan uang sungguhan.

## ADENDUM 2 (10 Des 2026): universe tercampur RWA
Bitget punya 926 kontrak USDT-M; **462 adalah RWA** (`isRwa=YES`: saham AS/Korea, ETF, emas/perak). Riset v0–v3 memakai semuanya.
Metode Orca = **crypto** top gainer, jadi RWA bukan bagian metode. Pemisahan (short T1 S0 X1, bersih lookahead, BTC bear):

| Periode | Crypto | RWA |
|---|---|---|
| Feb–Apr (v3) | **+0.352** (n 422), PF 1.75, maxDD 22.6 | −1.085 (n 3) |
| Apr–Jul | +0.036 (n 445), maxDD 78.8 | −0.029 (n 8) |
| Sep–Des | **+0.343** (n 286), PF 1.63, maxDD 47.0 | +0.060 (n 101) |
| Jul–Sep | −0.159 (n 54) | +0.038 (n 14) |

Keputusan: engine live hanya pair crypto (orca-journal DECISIONS D28). Catatan jujur: diputuskan setelah melihat data;
bukti yang sah adalah paper forward. Pola rezim tidak berubah: kuat 2 periode, datar 1, negatif 1.

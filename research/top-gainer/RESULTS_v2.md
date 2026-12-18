# RESULTS v2 — Squeeze Combo + filter rezim BTC 4H

Pra-registrasi: `PREREG_v2.md`. Periode uji ±27 Apr – 10 Jul 2026 (BTC: Mei sideways, Juni bear), dijalankan **sekali**.

## Vonis: GAGAL (dua arah)

| Arah | Kombinasi | n | Win% | Exp | PF | maxDD | Tanpa top-3 | Kontrol exp | Cek lolos |
|---|---|---|---|---|---|---|---|---|---|
| LONG | 0.015, 20, 2.5, 0, 1 | 49 | 40.8 | −0.103 | 0.83 | 12.2 | −14.2 | +0.112 | 1 / 6 |
| SHORT | 0.015, 20, 1.5, 1, 1 | 162 | 36.4 | −0.099 | 0.85 | 32.7 | −32.7 | −0.275 | 2 / 6 |

## Nilai tambah filter BTC (kombinasi sama, periode uji)

| Arah | Tanpa filter | Filter BTC (v2) | Filter BTC + koin 4H (C) |
|---|---|---|---|
| LONG | −0.219 (n 235, Juni −43.7R) | −0.103 (n 49) | −0.107 (n 39) |
| SHORT | −0.136 (n 200) | −0.099 (n 162) | −0.043 (n 119) |

Filter BTC mengurangi kerugian (terutama membuang long di Juni), tapi tidak membuat sistem positif.

## Diagnosis: bukan masalah biaya — edge kotor ≈ 0 di luar bulan tren kuat

Dengan filter BTC, per periode (biaya fee + slippage ≈ 0.11R per trade):

| Arah | Periode | n | Exp bersih | Exp kotor (sebelum biaya) |
|---|---|---|---|---|
| LONG | Uji v2 (Apr–Jul) | 49 | −0.103 | +0.004 |
| LONG | Jul–Sep (bull kuat, dipakai memilih) | 240 | +0.420 | +0.538 |
| LONG | Sep–Des (kantong bull Okt) | 69 | −0.133 | −0.005 |
| SHORT | Uji v2 (Apr–Jul) | 162 | −0.099 | +0.011 |
| SHORT | Jul–Sep (kantong bear) | 25 | +0.005 | +0.121 |
| SHORT | Sep–Des (bear kuat, dipakai memilih) | 144 | +0.368 | +0.478 |

Pola konsisten di 3 periode (225 hari):
1. Sistem untung besar hanya saat **tren besar yang kuat dan panjang** (altcoin rally Jul–Sep, crash Okt–Des).
2. Di pasar campuran/sideways, edge kotor ≈ 0 → biaya membuatnya rugi ≈ −0.1R/trade.
3. Filter BTC 4H vs EMA200 terlalu kasar: menyala juga di kantong tren pendek yang tidak menghasilkan.
4. Satu-satunya hal stabil: seleksi squeeze SHORT mengalahkan koin acak di ketiga periode.

## Konsekuensi

- Mencari parameter lagi di data yang sama = overfitting. Grid tidak diperluas.
- Pertanyaan yang tersisa: **bisakah "tren kuat" dikenali lebih awal di level koin?** → v3 = aturan Nanda
  (keselarasan EMA200 4H/1H/15m + struktur HH/HL), diuji sekali di periode baru (±Feb–Apr 2026).
- Sampai ada versi yang lolos, Sebastian tidak mengirim sinyal entry otomatis.

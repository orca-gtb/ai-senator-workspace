# RESULTS v1 — Squeeze Combo (EMA21/200 + BB 21/1.5)

Pre-registrasi: `PREREG_v1.md` (dikunci sebelum dijalankan). Periode segar dijalankan **sekali**.

## Vonis: GAGAL (dua arah)

| Arah | Kombinasi (G, P, V, A, RS) | n | Win% | Exp (R) | PF | maxDD (R) | Tanpa top-3 | Kontrol exp | Vonis |
|---|---|---|---|---|---|---|---|---|---|
| LONG | 0.015, 40, 2.5, 1, 1 | 233 | 45.1 | **+0.143** | 1.26 | **43.9** ✗ | +18.8 | +0.031 | GAGAL (1 dari 6 cek) |
| SHORT | 0.005, 20, 2.5, 0, 1 | 81 | 38.3 | **−0.199** ✗ | 0.70 ✗ | 21.3 ✗ | −28.5 ✗ | −0.238 | GAGAL (4 dari 6 cek) |

Cek per arah: n ≥ 60 · exp > +0.10R · PF ≥ 1.2 · maxDD ≤ 20R · total tanpa top-3 > 0 · lebih baik dari kontrol.

## Rezim pasar: dua periode berlawanan

| Periode | Tanggal (2026) | BTC | Rezim |
|---|---|---|---|
| Discovery | 24 Sep – 8 Des | 84.279 → 47.394 (−43,8%) | Bear |
| Segar | 11 Jul – 23 Sep | 64.093 → 86.170 (+34,4%) | Bull |

## Temuan inti: hasil mengikuti rezim, bukan setup

| Arah | Exp discovery (bear) | Exp segar (bull) | Unggul vs kontrol (disc / segar) |
|---|---|---|---|
| LONG | −0.181 | +0.143 | +0.165 / +0.112 |
| SHORT | +0.476 | −0.199 | +0.977 / +0.039 |

1. **Arah searah tren BTC menang, arah melawan tren kalah**, di kedua periode. Rezim mendominasi hasil.
2. **Filter squeeze LONG konsisten mengalahkan kontrol acak ~+0.11 s/d +0.17R** di dua rezim berbeda. Ini satu-satunya sinyal yang stabil: seleksinya menambah sesuatu, tapi tidak cukup untuk melawan tren.
3. **Keunggulan SHORT di discovery (+0.98R vs kontrol) runtuh jadi +0.04R** di periode segar. Ini overfitting: 48 kombinasi dicoba, yang terbaik menang karena kebetulan + rezim bear.
4. LONG di periode segar terkonsentrasi di September (+65.3R). Juli −12.9R dan Agustus −19.1R. maxDD 43.9R tidak layak.

## Rincian bulanan (periode segar)

| Bulan | LONG n | LONG total R | SHORT n | SHORT total R |
|---|---|---|---|---|
| Jul | 45 | −12.9 | 11 | +2.6 |
| Agu | 70 | −19.1 | 58 | −17.0 |
| Sep | 118 | +65.3 | 12 | −1.7 |

## Kombinasi short sekunder (bukan pilihan resmi, sekadar cek ketahanan)

| Kombinasi | n | Exp | PF | maxDD | Kontrol exp |
|---|---|---|---|---|---|
| 0.015, 40, 1.5, 0, 0 | 608 | −0.169 | 0.74 | 125.0 | −0.225 |
| 0.015, 20, 1.5, 1, 1 | 148 | −0.098 | 0.84 | 26.2 | −0.101 |

Semuanya negatif di rezim bull. Kesimpulan short tidak bergantung pada kombinasi yang dipilih.

## Implikasi untuk Sebastian

- v1 **tidak boleh** dipakai untuk sinyal live.
- Hipotesis v2 (lahir dari data ini, jadi **wajib** diuji di periode baru yang belum disentuh): setup squeeze v1 + **filter rezim BTC**, yaitu long hanya saat BTC bull, short hanya saat BTC bear. Plus batas drawdown.
- Kedua periode (Jul–Des 2026) sekarang sudah "terpakai". v2 harus diuji di periode lebih lama (≈ Apr–Jul 2026) dan/atau forward paper-trading.

## Reproduksi

```
python3 v1.py sim fresh '[[0.015,40,2.5,1,1],[0.005,20,2.5,0,1],[0.015,40,1.5,0,0],[0.015,20,1.5,1,1]]'
python3 v1_eval.py
```

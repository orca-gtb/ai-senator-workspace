# Hasil Sebastian Lab — Batch 1

Pra-registrasi: `PREREG_batch1.md` (dikunci commit `35a3298`, sebelum Validation/Holdout/Holdout-Bersih dibuka).
Mesin: `lab_engine.py`, seleksi: `lab_select.py`. Fee 0,12% pulang-pergi, slippage 0,05% per sisi, trigger seperti Hunter.
Kontrol: koin acak dari koin eligible non-kandidat, jumlah per hari sama, aturan sama, 5 seed digabung.

## Ringkasan putusan

| Arm | Hasil Holdout | Hasil Holdout-Bersih | Label akhir |
|---|---|---|---|
| ARM1 LONG (Top Gainer Hunter) | 0/5 finalis PASS, semua exp negatif | 0/5 PASS, semua exp negatif (−0,09 s/d −0,24) | **GAGAL** |
| ARM2 SHORT (modul short normal) | 0/5 finalis PASS (terbaik gagal maxDD 25,2 dan konsentrasi bulan 76%) | 0/5 PASS, terbaik +0,109 (B2) / +0,037 (finalis Holdout) | **GAGAL** |

Ambang PASS (semua wajib): n ≥ 60, exp ≥ +0,15R setelah fee, PF ≥ 1,3, unggul dari kontrol ≥ 0,20R/trade, maxDD ≤ 25R, ≤ 40% R dari satu bulan.

## Jejak commit

| Tahap | Commit | Berkas |
|---|---|---|
| Draf mesin + pra-registrasi | `9d13b68` | `PREREG_batch1.md`, `lab_*.py` |
| Pra-registrasi DIKUNCI | `35a3298` | `PREREG_batch1.md` |
| Discovery | `fb2def0` | `hasil/lab_b1_{long,short}_disc*.csv` |
| Validation (sekali) | `7583ec2` | `hasil/lab_b1_{long,short}_val.json` (dijalankan di HEAD `fb2def0`) |
| Holdout (sekali) | `1471234` | `hasil/lab_b1_{long,short}_hold.json` (dijalankan di HEAD `7583ec2`) |
| Holdout-Bersih (sekali) | `ab4214c` (dijalankan di HEAD `9bbae43`) | `hasil/lab_b1_{long,short}_bersih.json` |

## Periode

| Blok | Rentang | Catatan |
|---|---|---|
| Discovery | 15 Sep – 31 Des 2025 | sebagian dipakai riset v8 (Dual Squeeze long) |
| Validation | 1 Jan – 12 Feb 2026 | termasuk blok v4 (short −100,6R 1–12 Feb) |
| Holdout | 13 Feb – 30 Nov 2026 | TERCEMAR: dipakai pengembangan short PREREG_v3 dan long v5 |
| Holdout-Bersih | 1 Feb – 31 Agu 2025 | belum pernah dipakai riset apa pun |

---

## ARM1 LONG — Top Gainer Hunter

### Discovery (216 versi)

- Lolos Discovery (n ≥ 40 dan exp > 0): **30 dari 216**. Median exp semua versi −0,144R.
- Kandidat top gainer konsisten lebih baik dari koin acak di Discovery (median selisih vs kontrol +0,17R), tapi secara absolut tetap minus.
- Baseline K0A0B0C0D0: n 2096, win 28,6%, exp −0,133R, PF 0,81, total −278,6R.

Top 6 Discovery:

| Versi | n | Win% | Exp | PF | maxDD | Kontrol exp | Selisih |
|---|---|---|---|---|---|---|---|
| K1A2B0C1D0 | 70 | 25,7 | +0,234 | 1,36 | 10,2 | −0,321 | +0,555 |
| K1A2B1C1D0 | 70 | 25,7 | +0,234 | 1,36 | 10,2 | −0,321 | +0,555 |
| K1A0B0C1D0 | 71 | 23,9 | +0,191 | 1,27 | 13,4 | −0,241 | +0,432 |
| K1A0B0C1D1 | 71 | 12,7 | +0,181 | 1,31 | 13,6 | −0,256 | +0,437 |
| K1A0B1C1D1 | 71 | 14,1 | +0,124 | 1,21 | 13,5 | −0,255 | +0,379 |
| K1A0B1C1D0 | 71 | 23,9 | +0,122 | 1,17 | 13,4 | −0,241 | +0,363 |

Tabel lengkap: `hasil/lab_b1_long_disc.csv`.

### Efek per faktor (Discovery, selisih exp vs level 0 pada versi yang faktor lainnya sama)

| Faktor | Level | Selisih exp | Pasangan | Lebih baik % |
|---|---|---|---|---|
| K (kandidat) | K1 (K0 + 1%→2% ≤15 mnt) | −0,028 | 72 | 38,9 |
| K | K2 (top 10 bar 1H 06:00) | −0,003 | 72 | 55,6 |
| A (entry) | A1 (pullback EMA21 5m) | −0,021 | 72 | 31,9 |
| A | A2 (A0 + konfirmasi close) | −0,018 | 72 | 30,6 |
| B (SL) | B1 (min swing, 1,5 ATR) | −0,003 | 108 | 25,9 |
| C (filter) | C1 (BTC 4H > EMA200) | **+0,060** | 54 | 70,4 |
| C | C2 (RSI 1H 55–60) | −0,007 | 54 | 55,6 |
| C | C3 (C1 + C2) | −0,091 | 54 | 35,2 |
| D (exit) | D1 (BE +1R, trail +2R) | −0,034 | 72 | 25,0 |
| D | D2 (50% di +2R, hold 24 jam) | −0,044 | 72 | 20,8 |

Satu-satunya faktor yang membantu di Discovery: filter BTC 4H > EMA200 (C1). Itu sejalan dengan riset sebelumnya: long top gainer hanya hidup saat BTC bull.

### Finalis vs baseline vs kontrol (n / exp / exp kontrol)

| Versi | Discovery | Validation | Holdout |
|---|---|---|---|
| K0A0B0C0D0 (baseline) | 2096 / −0,133 / −0,251 | 839 / −0,108 / −0,134 | 5663 / −0,094 / −0,070 |
| K1A0B1C1D0 | 71 / +0,122 / −0,241 | 72 / −0,091 / −0,206 | 547 / −0,080 / +0,006 |
| K2A0B1C0D0 | 1026 / +0,002 / −0,272 | 413 / −0,093 / −0,098 | 2721 / −0,030 / −0,074 |
| K2A0B0C0D0 | 1026 / +0,008 / −0,274 | 413 / −0,111 / −0,099 | 2722 / −0,030 / −0,074 |
| K0A0B1C3D1 | 225 / +0,077 / −0,315 | 208 / −0,112 / +0,095 | 1518 / −0,134 / −0,046 |
| K0A0B0C3D1 | 225 / +0,065 / −0,313 | 208 / −0,113 / +0,095 | 1517 / −0,140 / −0,047 |

Catatan: semua versi di Validation negatif. Sesuai aturan, 5 teratas tetap dibawa ke Holdout.

### Holdout (13 Feb – 30 Nov 2026)

| Versi | n | Win% | Exp | PF | maxDD | Selisih vs kontrol | PASS |
|---|---|---|---|---|---|---|---|
| K0A0B0C0D0 (baseline) | 5663 | 28,4 | −0,094 | 0,87 | 638,3 | −0,024 | tidak |
| K2A0B0C0D0 | 2722 | 30,0 | −0,030 | 0,96 | 190,9 | +0,044 | tidak |
| K2A0B1C0D0 | 2721 | 30,0 | −0,030 | 0,96 | 192,2 | +0,044 | tidak |
| K1A0B1C1D0 | 547 | 28,2 | −0,080 | 0,88 | 72,3 | −0,086 | tidak |
| K0A0B1C3D1 | 1518 | 19,1 | −0,134 | 0,77 | 228,7 | −0,088 | tidak |
| K0A0B0C3D1 | 1517 | 18,8 | −0,140 | 0,76 | 238,4 | −0,093 | tidak |

Semua gagal di exp, PF, selisih kontrol, maxDD, dan konsentrasi bulan (total negatif).

### Holdout-Bersih (1 Feb – 31 Agu 2025)

| Versi | n | Win% | Exp | PF | maxDD | Exp kontrol | Selisih vs kontrol | PASS |
|---|---|---|---|---|---|---|---|---|
| K0A0B0C0D0 (baseline) | 4107 | 29,8 | −0,164 | 0,77 | 690,7 | −0,220 | +0,056 | tidak |
| K2A0B1C0D0 | 2038 | 29,1 | −0,093 | 0,87 | 233,8 | −0,211 | +0,118 | tidak |
| K2A0B0C0D0 | 2038 | 29,0 | −0,096 | 0,87 | 231,9 | −0,211 | +0,115 | tidak |
| K0A0B1C3D1 | 1354 | 19,1 | −0,185 | 0,69 | 271,8 | −0,143 | −0,042 | tidak |
| K0A0B0C3D1 | 1354 | 18,8 | −0,187 | 0,68 | 274,9 | −0,143 | −0,044 | tidak |
| K1A0B1C1D0 | 457 | 26,9 | −0,244 | 0,65 | 135,4 | −0,180 | −0,064 | tidak |

Semua gagal di 5 dari 6 syarat (hanya n yang terpenuhi). K2 (top 10 bar 1H 06:00) konsisten sedikit di atas kontrol (+0,04 di Holdout, +0,12 di Bersih), tapi tetap rugi setelah fee.

---

## ARM2 SHORT — modul short trade normal

### Discovery (216 versi)

- Lolos Discovery: **216 dari 216** (semua exp > 0). Median exp +0,529R, median selisih vs kontrol +0,403R.
- Baseline A0B0C0D0E0: n 722, win 44,2%, exp +0,231R, PF 1,39 (mirip PREREG_v3 in-sample +0,210).
- Discovery jatuh di rezim crash alt Okt–Nov 2025. Hampir semua R datang dari dua bulan itu; September dan Desember negatif.
- Hasil B2 (SL di swing high 1H) yang sangat tinggi (exp sampai +1,29R) sudah dicek manual pada trade CUSDT 30 Okt 2025: pivot terkonfirmasi sebelum entry, tidak ada lookahead. Itu efek rezim, bukan bug. Di Validation B2 jatuh ke +0,11 dan kalah dari kontrol.

Top 6 Discovery:

| Versi | n | Win% | Exp | PF | maxDD | Kontrol exp | Selisih |
|---|---|---|---|---|---|---|---|
| A1B2C3D2E1 | 85 | 77,6 | +1,289 | 7,63 | 4,9 | +0,294 | +0,995 |
| A1B2C2D2E1 | 85 | 77,6 | +1,289 | 7,63 | 4,9 | +0,294 | +0,995 |
| A1B2C2D1E1 | 85 | 82,4 | +1,264 | 8,66 | 5,1 | +0,253 | +1,011 |
| A1B2C3D1E1 | 85 | 82,4 | +1,264 | 8,66 | 5,1 | +0,253 | +1,011 |
| A1B2C3D0E1 | 85 | 78,8 | +1,253 | 7,24 | 4,6 | +0,241 | +1,012 |
| A1B2C2D0E1 | 85 | 78,8 | +1,253 | 7,24 | 4,6 | +0,241 | +1,012 |

Tabel lengkap: `hasil/lab_b1_short_disc.csv`.

### Efek per faktor (Discovery)

| Faktor | Level | Selisih exp | Pasangan | Lebih baik % |
|---|---|---|---|---|
| A (entry) | A1 (close 5m berikutnya di bawah low trigger) | +0,246 | 72 | 100 |
| A | A2 (retest EMA21 lalu merah) | −0,166 | 72 | 0 |
| B (SL) | B1 (maks swing, +1,5 ATR) | 0,000 | 72 | 0 (identik) |
| B | B2 (swing high 1H terakhir) | +0,370 | 72 | 100 |
| C (filter) | C1 (+ breadth < 40%) | 0,000 | 54 | 0 (identik) |
| C | C2 (+ RSI 4H ≤ 55) | +0,055 | 54 | 96,3 |
| C | C3 (C1 + C2) | +0,055 | 54 | 96,3 |
| D (exit) | D1 (BE +1R, trail +2R) | −0,067 | 72 | 5,6 |
| D | D2 (50% di +2R, hold 24 jam) | −0,048 | 72 | 36,1 |
| E (jendela) | E1 (07.00–13.00 WIB saja) | **+0,293** | 108 | 100 |

Duplikat yang perlu dicatat:
- B1 identik dengan B0 di semua versi Discovery (jarak entry ke SL B0 hampir selalu > 1,5 ATR; sudah diperingatkan di pra-registrasi).
- C1 identik dengan C0 di Discovery: setiap kali BTC 4H < EMA200, breadth sudah < 40%.
Jadi ruang versi efektif jauh lebih kecil dari 216.

### Finalis vs baseline vs kontrol (n / exp / exp kontrol)

| Versi | Discovery | Validation | Holdout |
|---|---|---|---|
| A0B0C0D0E0 (baseline) | 722 / +0,231 / +0,186 | 241 / −0,347 / −0,185 | 1177 / +0,157 / +0,016 |
| A0B0C0D1E1 | 303 / +0,440 / +0,032 | 80 / +0,135 / +0,067 | 457 / +0,446 / +0,169 |
| A0B0C1D1E1 | 303 / +0,440 / +0,032 | 80 / +0,135 / +0,067 | 443 / +0,448 / +0,175 |
| A0B1C0D1E1 | 303 / +0,440 / +0,032 | 80 / +0,135 / +0,067 | 457 / +0,446 / +0,169 |
| A0B1C1D1E1 | 303 / +0,440 / +0,032 | 80 / +0,135 / +0,067 | 443 / +0,448 / +0,175 |
| A0B2C2D1E1 | 251 / +1,105 / +0,207 | 64 / +0,112 / +0,462 | 350 / +0,185 / +0,124 |

Empat dari lima finalis praktis satu versi yang sama (B0=B1, C0≈C1). Secara efektif hanya 2 finalis berbeda.

### Holdout (13 Feb – 30 Nov 2026)

| Versi | n | Win% | Exp | PF | maxDD | Bulan maks | Selisih vs kontrol | Gagal di |
|---|---|---|---|---|---|---|---|---|
| A0B0C0D0E0 (baseline) | 1177 | 46,7 | +0,157 | 1,28 | 85,8 | 64% | +0,141 | PF, kontrol, maxDD, bulan |
| A0B0C0D1E1 | 457 | 65,2 | +0,446 | 2,21 | 25,2 | 76% | +0,277 | maxDD, bulan |
| A0B0C1D1E1 | 443 | 65,5 | +0,448 | 2,22 | 26,0 | 77% | +0,273 | maxDD, bulan |
| A0B1C0D1E1 | 457 | 65,2 | +0,446 | 2,21 | 25,2 | 76% | +0,277 | maxDD, bulan |
| A0B1C1D1E1 | 443 | 65,5 | +0,448 | 2,22 | 26,0 | 77% | +0,273 | maxDD, bulan |
| A0B2C2D1E1 | 350 | 61,4 | +0,185 | 1,50 | 50,0 | 142% | +0,061 | kontrol, maxDD, bulan |

Rincian bulanan finalis terbaik A0B0C0D1E1 di Holdout (analisis deskriptif setelah tahap ditutup, bukan seleksi):

| Bulan | Trade | Exp | Total R |
|---|---|---|---|
| 2026-02 | 68 | +0,24 | +16,6 |
| 2026-03 | 78 | +0,46 | +35,6 |
| 2026-04 | 7 | +0,71 | +5,0 |
| 2026-05 | 86 | −0,04 | −3,1 |
| 2026-06 | 109 | +1,42 | **+154,9** |
| 2026-07 | 24 | −0,12 | −3,0 |
| 2026-08 | 11 | +0,16 | +1,8 |
| 2026-10 | 11 | −0,38 | −4,2 |
| 2026-11 | 63 | 0,00 | 0,0 |

Tanpa Juni 2026: n 348, exp +0,14, PF 1,33, maxDD 26,2. Edge-nya bergantung pada satu bulan crash.

### Holdout-Bersih (1 Feb – 31 Agu 2025)

| Versi | n | Win% | Exp | PF | maxDD | Exp kontrol | Selisih vs kontrol | PASS |
|---|---|---|---|---|---|---|---|---|
| A0B0C0D0E0 (baseline) | 335 | 39,7 | −0,038 | 0,94 | 74,7 | +0,089 | −0,127 | tidak |
| A0B0C0D1E1 | 105 | 59,0 | +0,037 | 1,08 | 15,4 | +0,006 | +0,031 | tidak |
| A0B1C0D1E1 | 105 | 59,0 | +0,036 | 1,08 | 15,5 | +0,005 | +0,031 | tidak |
| A0B0C1D1E1 | 102 | 58,8 | −0,003 | 0,99 | 15,4 | −0,023 | +0,020 | tidak |
| A0B1C1D1E1 | 102 | 58,8 | −0,004 | 0,99 | 15,5 | −0,024 | +0,020 | tidak |
| A0B2C2D1E1 | 88 | 48,9 | +0,109 | 1,20 | 15,2 | +0,146 | −0,037 | tidak |

Finalis terbaik Holdout (A0B0C0D1E1, +0,446) turun ke +0,037 di data yang belum pernah disentuh. Lolos n dan maxDD, gagal exp, PF, kontrol, dan konsentrasi bulan.

---

## Bacaan jujur

1. **ARM1 LONG (Top Gainer Hunter) tidak punya edge sebagai sistem mekanis.** Lima blok data (Discovery, Validation, Holdout, Holdout-Bersih) memberi exp baseline −0,09 sampai −0,16R per trade setelah fee. Ini konsisten dengan v5 (−0,196) dan v8 (−0,370). Memilih top gainer memang lebih baik dari koin acak di sebagian periode, tapi tidak cukup untuk menutup fee dan SL. Kalau metode ini menghasilkan uang di tangan Nanda, sumbernya ada di keputusan manual yang tidak tertangkap aturan K/A/B/C/D di sini, bukan di aturan itu sendiri.
2. **ARM2 SHORT punya dua pola yang muncul berulang tapi belum lolos:** jendela pagi saja (E1, 07.00–13.00 WIB) dan BE di +1R (D1). Finalis E1+D1 positif di Discovery, Validation, dan Holdout, tapi di Holdout 76% R datang dari Juni 2026, dan di Holdout-Bersih tinggal +0,04R. Bacaan paling jujur: short ini mengikuti rezim crash, bukan edge yang stabil.
3. **B2 (SL di swing high 1H)** adalah contoh klasik overfit rezim: +1,1R di Discovery, kalah dari kontrol di Validation, Holdout, dan Bersih.
4. **Ruang versi lebih kecil dari yang terlihat.** B1 = B0 (long dan short), C1 = C0 (short). 216 versi per arm efektifnya jauh lebih sedikit, jadi risiko multiple testing sebenarnya lebih rendah dari angka 432, tapi tetap ada.
5. **Label akhir: GAGAL untuk kedua arm.** Tidak ada versi yang boleh dipromosikan ke produksi dari Batch 1.

Usulan riset lanjutan (butuh pra-registrasi baru, bukan tuning ulang Batch 1):
- Short E1+D1 sebagai hipotesis tunggal, diuji dengan pembagian rezim BTC eksplisit (misalnya hanya saat BTC 1D di bawah EMA50) supaya ketergantungan pada bulan crash bisa diukur langsung.
- Untuk long: uji yang terpisah dari aturan mekanis, misalnya jurnal trade manual Nanda dibandingkan dengan kontrol koin acak di hari yang sama, untuk mencari di mana edge manualnya berasal.

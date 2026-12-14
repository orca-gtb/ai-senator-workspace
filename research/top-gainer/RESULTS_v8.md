# Hasil v8: Dual Squeeze LONG (varian V3) — uji sekali di blok v8

- Blok v8: hari kandidat 15 Sep – 24 Nov 2025. Belum pernah dipakai di v0–v7.
- Pra-registrasi `PREREG_v8_dual_squeeze.md` dikunci di commit ee1b212, sebelum data blok v8 diunduh. Varian V3 dipilih
  Nanda berdasarkan jumlah sinyal saja.
- Dijalankan SEKALI (`v8_dual_squeeze.py test`).
- Universe 382 koin crypto, 71 hari, 1.364 kandidat (20 teratas 24h% per hari, kurang dari 20 di hari yang turun semua)
  dan 1.364 kontrol acak.
- File angka: `hasil/v8_test.json`, `hasil/v8_count_lama.json`.

## Vonis

| Hipotesis | Vonis | n | win% | exp (R) | PF | total (R) | maxDD (R) | tanpa top-3 | rata-rata menang |
|---|---|---|---|---|---|---|---|---|---|
| H1 kandidat top gainer | **GAGAL** | 53 | 32,1 | −0,370 | 0,48 | −19,6 | 20,8 | −25,9 | 1,04R |
| H1 kontrol acak | — | 21 | 23,8 | −0,486 | 0,39 | −10,2 | 12,6 | −14,6 | 1,33R |
| H2 di atas EMA200 harian | **BELUM CUKUP DATA** | 14 | 35,7 | −0,183 | 0,73 | −2,6 | 4,6 | −8,0 | 1,36R |
| H2 kontrol acak | — | 8 | 50,0 | +0,124 | 1,23 | +1,0 | 2,2 | −3,2 | 1,32R |

Cek H1:
- exp > 0: ❌
- exp > kontrol: ✅ (−0,370 vs −0,486)
- Tingkat LAYAK DIPASANG: semua ❌

Kandidat memang sedikit lebih baik dari koin acak, tapi dua-duanya rugi. "Lebih baik dari acak" tidak berarti untung.

H2: 24 trade kandidat dan 6 trade kontrol tidak punya riwayat 1D ≥ 200 hari, jadi keluar dari H2 sesuai prereg.
n 14 di bawah 30, jadi tidak ada kesimpulan untuk H2. Angkanya juga negatif.

## Deskriptif (tidak menentukan vonis)

| Bulan | n | exp (R) | total (R) |
|---|---|---|---|
| Sep 2025 (mulai 15 Sep) | 16 | −0,570 | −9,1 |
| Okt 2025 | 24 | −0,367 | −8,8 |
| Nov 2025 (s/d 24 Nov) | 13 | −0,127 | −1,7 |

| 24h% kandidat | n | exp (R) |
|---|---|---|
| 0–5% | 19 | −0,342 |
| 5–15% | 30 | −0,299 |
| 15–30% | 4 | −1,036 |

| Regime BTC 4H saat entry | n | exp (R) | total (R) |
|---|---|---|---|
| BTC di atas EMA200 (bull) | 20 | −0,593 | −11,9 |
| BTC di bawah EMA200 (bear) | 33 | −0,235 | −7,7 |

Cara trade berakhir:
- 36 dari 53 kena SL awal, 17 kena SL+ (trailing).
- MFE median hanya 0,59R. Cuma 18 trade yang sempat mencapai +1,5R, dan 3 trade yang sempat +3R. Trade terbaik +2,4R.
- Jarak SL median 2,52%.

Artinya, setelah pemicu, harga jarang lanjut jauh. Ledakan yang diharapkan dari squeeze tidak muncul di sinyal ini.
Rugi terjadi di semua bulan, di semua kelompok 24h%, dan bahkan saat BTC bull.

## Catatan
1. Estimasi dari blok lama ±86 sinyal per blok; di v8 ada 55 sinyal (53 trade setelah dedupe). Selisihnya wajar:
   Sep–Nov 2025 lebih sering turun, dan setiap hari kandidatnya tidak selalu 20.
2. Survivorship bias (dicatat di prereg): koin yang sudah delisting tidak ada di data. Bias ini cenderung membuat
   long terlihat lebih baik, jadi hasil aslinya kemungkinan tidak lebih baik dari angka di atas.
3. Ini uji ketiga modul long yang gagal: long squeeze 5m (v0–v3, −0,31R), long A1–A8 (v5, −0,196R), dan
   Dual Squeeze V3 (v8, −0,370R). Polanya konsisten: aturan long mekanis pada top gainer belum punya edge.

## Kesimpulan untuk Sebastian
- Dual Squeeze LONG versi V3 **tidak dipasang** ke Hunter.
- H2 tidak bisa disimpulkan (n 14).
- Langkah paling berguna berikutnya bukan varian aturan baru, melainkan data keputusan Nanda sendiri lewat `/catat`.
  Setelah ±30 catatan, bandingkan setup yang Nanda ambil dengan sinyal mesin di hari yang sama. Dari situ kelihatan
  syarat mana yang Nanda pakai tapi belum ada di aturan.

## Ringkas untuk jurnal

```
14 Des 2026 — Dual Squeeze LONG V3, blok v8 (15 Sep – 24 Nov 2025), uji sekali
H1 top gainer : GAGAL  exp -0,370R (n 53), PF 0,48, total -19,6R | kontrol acak -0,486R (n 21)
H2 > EMA200 1D: BELUM CUKUP DATA (n 14, exp -0,183R)
Pola          : 36/53 kena SL awal, MFE median 0,59R, trade terbaik +2,4R
Keputusan     : tidak dipasang. Long mekanis gagal 3 kali (v0-v3, v5, v8).
Berikutnya    : /catat keputusan nyata, bandingkan dengan sinyal mesin setelah ±30 catatan.
```

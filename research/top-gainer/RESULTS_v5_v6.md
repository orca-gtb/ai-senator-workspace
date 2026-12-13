# Hasil v6 (3 jendela WIB) & v5 (modul long A1–A8) — uji sekali di blok v4

Blok vonis = `v4` (trade ±29 Nov 2025 – 12 Feb 2026), sama dengan RESULTS_v4_v7.md. Tiap hipotesis dijalankan SEKALI.
Ambang dikunci sebelum simulasi:
- PREREG_v6 (3 jendela): commit 77a2f75.
- PREREG_v5 (long A1–A8): commit b80404b. Adendum kandidat B2: `PREREG_v5b_B2.md` (commit b115b18).

Engine sama dengan semua uji sebelumnya: fee 0,06%/sisi + slip 0,05%, data 5m, exit X1 (SL+ aktif +1,5R, pivot 3,
maks 72 jam, tanpa TP). Short hanya saat BTC 4H < EMA200, long hanya saat BTC 4H > EMA200.

File angka: `hasil/v6_report.json`, `hasil/v6_test.json`, `hasil/v5_secondary.json`, `hasil/v5_test.json`, `hasil/v5_desc.json`.

## Vonis

| Uji | Vonis | Inti |
|---|---|---|
| v6: kandidat di 3 jendela (06–09, 13–14, 17–19.30 WIB) | **GAGAL** | ALL exp −0,193 (n 1627), total −314,5R. Tambahan di luar 06:00: exp −0,194 (n 1357) |
| v5: long A1–A8, kandidat B2, exit X1 | **GAGAL** | exp −0,196 (n 39), PF 0,73, rata-rata menang 1,91R |
| v5: long A1–A8, exit X2 (sekunder) | **GAGAL** | exp −0,237 (n 39) |

Dua-duanya gagal di data baru dan juga gagal di data lama (v6: 3 dari 4 periode lama; v5: gabungan v3+oos+fresh).
Ini bukan kasus "lolos di in-sample, jatuh di out-of-sample". Idenya memang tidak menambah edge dalam bentuk aturan ini.

## v6 — 3 jendela WIB (short)

Pertanyaan: kalau kandidat juga dicari di jam 07, 08, 13, 17, 18 dan 19:00–19:30 (bukan cuma bar 06:00),
apakah hasil per hari naik?

### Vonis di v4 (sekali)

| Varian | n | win% | exp (R) | PF | maxDD (R) | total (R) | R/hari |
|---|---|---|---|---|---|---|---|
| W0 = 06:00 saja (aturan sekarang) | 346 | 34,4 | −0,271 | 0,61 | 106,9 | −93,8 | −1,25 |
| ALL = semua jendela | 1627 | 33,7 | −0,193 | 0,72 | 336,7 | −314,5 | −4,19 |
| Tambahan (ALL tanpa W0) | 1357 | 33,2 | −0,194 | 0,73 | 286,1 | −262,6 | −3,50 |
| Kontrol acak (semua jendela) | 1928 | 36,0 | −0,033 | 0,95 | 286,0 | −63,2 | −0,84 |

Cek PREREG_v6: n ≥ 60 ✅ · exp > +0,10 ❌ · PF ≥ 1,2 ❌ · maxDD ≤ 20R ❌ · tanpa top-3 > 0 ❌ · > kontrol ❌ ·
tambahan exp > +0,10 ❌ · tambahan PF ≥ 1,2 ❌ · tambahan n ≥ 30 ✅ · R/hari ALL > W0 ❌.

W0 di sini = angka X1 di RESULTS_v4_v7.md: n 346, exp −0,271, total −93,8R, PF 0,61, tanpa top-3 −110,8R, semuanya
cocok persis. Jadi data 5m kontinu yang baru dan engine konsisten dengan uji sebelumnya. Satu-satunya beda: maxDD
106,9R di sini vs 107,9R di v4. Penyebabnya urutan trade yang jam masuknya sama persis (sort tidak stabil). Set trade-nya
identik.

### 4 periode lama (deskriptif, tidak menentukan vonis)

| Periode | W0 exp | W0 total | ALL exp | ALL total | R/hari W0 → ALL |
|---|---|---|---|---|---|
| v3 | +0,340 | +147,5 | −0,067 | −114,8 | +1,97 → −1,53 |
| oos | +0,139 | +68,2 | −0,027 | −52,8 | +0,91 → −0,70 |
| fresh | −0,138 | −7,6 | −0,053 | −19,9 | −0,10 → −0,26 |
| disc | +0,397 | +117,8 | +0,108 | +152,8 | +1,57 → +2,04 |
| **v4 (vonis)** | −0,271 | −93,8 | −0,193 | −314,5 | −1,25 → −4,19 |

Hanya `disc` yang naik. `disc` adalah periode tempat metode ini ditemukan, jadi paling bias.

### Per jendela, 4 periode lama + v4 (exp R, n)

| Fase | v3 | oos | fresh | disc | v4 |
|---|---|---|---|---|---|
| F1 pagi 06–09 | −0,018 (1150) | −0,004 (1318) | +0,023 (224) | +0,143 (965) | −0,261 (1201) |
| F2 siang 13–14 | −0,427 (291) | −0,000 (466) | −0,057 (86) | +0,025 (234) | −0,286 (417) |
| F3 sore 17–19.30 | −0,043 (636) | −0,173 (777) | −0,212 (169) | −0,026 (713) | −0,090 (582) |

Per jam (deskriptif, n di kurung):

| Jam WIB | v3 | oos | fresh | disc | v4 |
|---|---|---|---|---|---|
| 06 | +0,362 (411) | +0,164 (439) | −0,055 (48) | +0,370 (252) | −0,200 (245) |
| 07 | −0,067 (289) | −0,051 (373) | +0,001 (76) | −0,254 (293) | −0,143 (485) |
| 08 | −0,382 (358) | −0,063 (373) | +0,145 (79) | +0,273 (317) | −0,376 (270) |
| 13 | −0,528 (225) | +0,045 (335) | −0,106 (56) | −0,029 (161) | −0,315 (247) |
| 17 | −0,000 (244) | −0,230 (183) | −0,001 (49) | +0,060 (150) | −0,201 (180) |
| 18 | +0,040 (144) | −0,135 (165) | −0,412 (47) | +0,100 (106) | +0,195 (100) |
| 19:00–19:30 | +0,107 (51) | −0,447 (74) | −0,198 (17) | +0,246 (133) | −0,002 (100) |

Baca tabel ini dengan benar:
- Jam 06 adalah satu-satunya jam yang positif di 3 dari 4 periode lama. Semua jam lain campur aduk tanpa pola.
- Jam 18 positif di v4 (+0,195, n 100), tapi di oos −0,135 dan fresh −0,412. **Jangan** dipilih jadi aturan.
  Memilih jam terbaik setelah melihat tabel = overfitting.
- Baris "jam 06" lebih kecil dari W0 (mis. v4: 245 vs 346) karena aturan dedupe: satu simbol cuma boleh punya satu
  trade aktif. Di varian ALL, simbol yang masih terisi trade dari jendela kemarin tidak bisa masuk lagi jam 06.

### Keterbatasan v6 (diungkap, angka tidak diubah)
1. Kontrol di setengah bar 19:00–19:30 hampir selalu gugur: konfirmasi turun 2% dalam setengah bar jarang terjadi di koin
   acak. Kontrol jadi hampir tidak punya trade di jam itu. Asimetri kecil; vonis tetap GAGAL walau jam itu dibuang
   (F1 dan F2 sendiri sudah negatif di v4).
2. Kontrol v6 (semua jendela, exp −0,033) berbeda dari kontrol v4 (hanya 06:00, exp +0,225). Dua-duanya mengalahkan
   kandidat di blok v4.

## v5 — modul long A1–A8 (kandidat B2)

Kandidat B2 = koin crypto dengan 24h% ≥ −3% pada 07:00 WIB (koreksi Nanda 10 Des). Entry = squeeze EMA21/EMA200 +
A1–A8 + pemicu T1. A7 (jam) tidak dipakai sebagai filter, hanya dilaporkan.

### Vonis di v4 (sekali)

| Exit | n | win% | exp (R) | PF | maxDD (R) | total (R) | tanpa top-3 | rata-rata menang |
|---|---|---|---|---|---|---|---|---|
| X1 (utama) | 39 | 28,2 | −0,196 | 0,73 | 11,6 | −7,7 | −20,1 | 1,91R |
| X2 (sekunder) | 39 | 25,6 | −0,237 | 0,70 | 13,2 | −9,2 | −21,7 | 2,16R |
| Kontrol acak X1 | 33 | 24,2 | −0,307 | 0,58 | 15,4 | −10,1 | −18,6 | 1,78R |

Cek PREREG_v5 (X1): n ≥ 60 ❌ · exp > +0,10 ❌ · PF ≥ 1,2 ❌ · maxDD ≤ 20R ✅ · tanpa top-3 > 0 ❌ · > kontrol ✅ ·
rata-rata menang ≥ 2R ❌.

Catatan: X2 dijalankan sebagai sekunder karena prereg v5 berbunyi "varian pilihan v4 bila v4 sudah memilih satu".
v4 in-sample memilih X2, lalu X2 gagal di uji v4 (RESULTS_v4_v7.md). Jadi X2 di sini hanya pelengkap.

### Sekunder: v3 + oos + fresh digabung (sudah pernah dipakai untuk riset long)

| Exit | n | win% | exp (R) | PF | maxDD (R) | total (R) | rata-rata menang | Kontrol exp |
|---|---|---|---|---|---|---|---|---|
| X1 | 175 | 28,6 | −0,243 | 0,68 | 43,6 | −42,5 | 1,78R | −0,210 (n 163) |
| X2 | 175 | 25,1 | −0,228 | 0,72 | 42,2 | −39,8 | 2,27R | −0,201 (n 163) |

Di data lama pun gagal, dan kalah dari kontrol acak.

### Ablasi (lepas satu syarat, X1, exp R dan n)

| Set | Sekunder | v4 |
|---|---|---|
| SEMUA A1–A8 | −0,243 (175) | −0,196 (39) |
| tanpa A1 (potong EMA21 ≥3x) | −0,253 (226) | −0,208 (48) |
| tanpa A2 (volume kering) | −0,196 (616) | −0,175 (125) |
| tanpa A3 (sapuan EMA200) | −0,213 (290) | −0,163 (68) |
| tanpa A4 (EMA200 naik) | −0,209 (183) | −0,239 (41) |
| tanpa A5 (1H searah) | −0,263 (238) | −0,069 (57) |
| tanpa A6 (likuiditas ≥5 jt) | −0,183 (1361) | −0,039 (220) |
| tanpa A8 (bukan sisa sumbu) | −0,247 (177) | −0,196 (39) |

Artinya: tidak ada satu tanda pun yang jelas membantu. Melepas A2 atau A6 malah membuat exp sedikit lebih baik
dengan n jauh lebih besar. Di v4, A8 tidak pernah menyaring apa-apa (n sama). Semua baris tetap negatif.

### Per jendela WIB (A7, deskriptif, X1)

| Jendela | Sekunder | v4 |
|---|---|---|
| 06–09 | −0,531 (26) | −0,659 (5) |
| 13–14 | −0,521 (7) | −0,613 (3) |
| 17–19.30 | +0,036 (25) | +0,469 (7) |
| 21–23 | −0,821 (17) | +0,304 (2) |
| lainnya | −0,120 (100) | −0,292 (22) |

Jendela sore 17–19.30 satu-satunya yang tidak negatif di dua blok. Tapi n 25 + 7 terlalu kecil untuk apa pun.
Statusnya hipotesis baru, bukan edge.

### Kelompok 24h% dan 7D (deskriptif, sesuai adendum B2, X1)

(diisi dari `hasil/v5_desc.json`)

## Kesimpulan untuk Sebastian

1. **Jendela tambahan tidak dipasang.** Hunter tetap mencari kandidat short di bar 06:00 saja. Data tidak mendukung
   menambah jam 07/08/13/17/18/19.
2. **Modul long A1–A8 tidak dipasang.** Tidak ada edge, bahkan di data lama.
3. **Modul short yang sekarang jalan (paper) tetap tidak terkonfirmasi** di blok v4 (lihat RESULTS_v4_v7.md).
   Hunter tetap mode paper. Tidak ada perubahan kode produksi tanpa keputusan Nanda.
4. Pola yang konsisten dari semua uji: aturan mekanis yang ditulis dari penjelasan + gambar belum menangkap keputusan
   diskresioner Nanda. Sumber data yang paling jujur berikutnya adalah trade nyata Nanda sendiri (jam masuk, koin, alasan),
   dicatat berdampingan dengan alert Hunter di hari yang sama. Dari situ bisa dicari bedanya.

# Hasil v4 (batas posisi + exit) & v7 (lebar pasar) — uji sekali di blok v4

Blok v4 = 25 Okt 2025 – 12 Feb 2026 (data 1H). Trade short di jendela ±29 Nov 2025 – 12 Feb 2026.
Belum pernah disentuh sebelum hari ini. Dijalankan sekali. Ambang dikunci lebih dulu:
- PREREG_v4: commit b80404b.
- PREREG_v7: commit 8cc963d, 17:40 UTC, sebelum hasil v4 dilihat.

File angka: `hasil/v4_insample.json`, `hasil/v4_test.json`, `hasil/v7_test.json`.

## Vonis

| Uji | Vonis | Inti |
|---|---|---|
| v4-B exit X2 (SL+ mulai +2R) | **GAGAL** | exp −0,346 (n 346), lebih buruk dari X1 −0,271 |
| v7 B3 cap2 (pemicu ke-3+, batas 2) | **GAGAL** | exp −0,332 (n 85), lebih buruk dari basis cap2 −0,044 |
| Modul short v3 itu sendiri (X1, tanpa batas) | **tidak lolos ambang PREREG_v3 di v4** | exp −0,271, total −93,8R, PF 0,61, maxDD 107,9R |
| Kontrol acak (engine sama, koin acak) | — | exp **+0,225**, total +93,9R |

**Arti terpenting:** di blok v4, short pada kandidat (top gainer yang turun ≥2% dari open bar 06:00 WIB)
**lebih buruk daripada short di koin acak**. Di 4 periode in-sample, kandidat mengalahkan kontrol.
Edge modul short yang sekarang jalan di Hunter (paper) **tidak terkonfirmasi** di data baru.

## Rincian per bulan (X1, tanpa batas)

| Bulan | Kandidat n | exp | total | Kontrol n | exp | total |
|---|---|---|---|---|---|---|
| Nov 2025 | 1 | −1,06 | −1,1 | 7 | −0,20 | −1,4 |
| Des 2025 | 110 | −0,09 | −10,2 | 138 | −0,08 | −10,8 |
| Jan 2026 | 56 | +0,32 | +18,1 | 83 | +0,58 | +47,8 |
| 1–12 Feb 2026 | 179 | **−0,56** | **−100,6** | 189 | +0,10 | +18,3 |

Kerugian terpusat di 12 hari awal Feb 2026. Di luar Feb pun kandidat tidak lebih baik dari kontrol
(+6,8R dari 167 trade vs kontrol +35,6R dari 228 trade).

## Bagian A PREREG_v4 (deskriptif, in-sample): batas posisi

| Periode | Tanpa batas | Batas 2 |
|---|---|---|
| v3 | +147,5R | −6,1R |
| oos | +68,2R | +0,6R |
| disc | +117,8R | +29,9R |
| fresh | −7,6R | −10,8R |

Batas 2 (FIFO) mengambil entry terawal tiap hari, dan itu yang terburuk (exp entry ke-1: +0,006, entry ke-2: −0,142).
Hipotesis perbaikannya (v7, ambil pemicu ke-3+) **gagal** di v4.

## Catatan jujur
- 3 uji di blok yang sama (v4, v6, v7) → peluang lolos kebetulan naik. Di sini semuanya justru gagal, jadi tidak ada klaim yang diselamatkan.
- Universe = kontrak yang masih listing hari ini (bias survivor, sama seperti v0–v3).
- Satu blok 75 hari tetap satu rezim. Ini bukti kuat bahwa edge short **tidak stabil antar-rezim**, bukan bukti bahwa ia pasti nol.
- Ambang tidak diubah setelah melihat hasil.

## Implikasi untuk Hunter (keputusan Nanda, belum ada perubahan kode)
- Hunter tetap **paper**. Tidak ada dasar untuk uang sungguhan di modul short ini.
- Paper forward tetap berguna sebagai bukti tambahan. Syarat uang tetap n ≥ 60 + lolos ambang PREREG_v3.
- Jangan menambah aturan baru dari hasil v4 (overfit). Pertanyaan berikutnya yang sah, dan harus pra-registrasi dulu:
  kenapa kandidat kalah dari koin acak di rezim Feb 2026 (short squeeze di koin yang baru naik?).
  Data aliran uang (Tahap 3) dan fills-history bisa dipakai di sini.

# Pra-registrasi v7: konfirmasi "lebar pasar" untuk eksekusi manual (batas 2 posisi) — modul SHORT-bear

Dikunci 13 Des 2026 **sebelum** hasil uji v4 (`v4_test.json`) dilihat. Skrip: `v7_breadth.py`.

## Asal hipotesis (in-sample, jadi BUKAN bukti)
Bagian A PREREG_v4 (4 periode lama, X1): batas 2 posisi menghancurkan hasil. Contoh v3: tanpa batas +147,5R,
batas 2 −6,1R. Diagnosa deskriptif: batas FIFO selalu mengambil entry terawal hari itu, dan itu yang terburuk.

| Urutan entry dalam hari | n | win% | exp |
|---|---|---|---|
| ke-1 | 148 | 38,5 | +0,006 |
| ke-2 | 109 | 36,7 | −0,142 |
| ke-3 | 81 | 44,4 | +0,360 |
| ke-4..5 | 90 | 52,2 | +0,532 |
| ke-11+ | 568 | 55,3 | +0,412 |

Tafsiran: short alt berhasil saat dump-nya **massal** (banyak koin memicu di hari yang sama); pemicu pertama
sering palsu. Ini cocok dengan aturan BTC bear: lebar pasar = konfirmasi tambahan.

## Aturan uji (primer, satu-satunya penentu lolos/gagal)
**B3 cap2:** engine sama persis (PREREG_v3 short T1 S0 X1, gerbang BTC 4H < EMA200, entry close (T+1j, T+17j]).
Hitung semua pemicu entry valid hari itu (urut waktu entry, seri: simbol A–Z). Trade hanya boleh diambil
bila ia pemicu **ke-3 atau lebih** hari itu. Lalu batas 2 posisi terbuka (FIFO, sama dengan PREREG_v4 bagian A).
Bisa dijalankan live: Hunter tahu jumlah pemicu yang sudah terjadi hari itu.

In-sample (sudah dilihat): disc +0,460 (n 60) · fresh +0,582 (15) · oos +0,269 (79) · v3 −0,075 (44).

## Periode uji
Blok v4 (±29 Nov 2025 – 12 Feb 2026, `BLOK=4`), sekali jalan.

## Ambang lolos (semua wajib)
n ≥ 60 · exp > +0,10R · PF ≥ 1,2 · maxDD ≤ 20R · total tanpa top-3 > 0 · exp > exp **basis cap2** (FIFO tanpa B3) di v4.
n 30–59 dengan semua cek lain lolos = INDIKATIF (boleh paper, bukan uang). n < 30 = belum cukup data.

## Deskriptif saja (tidak menentukan lolos)
- B3+W8 cap2 (tambahan: entry ≤ 8 jam setelah bar kandidat). In-sample n kecil (3–26 per periode).
- B3 tanpa batas posisi, dan basis tanpa batas.

## Catatan kejujuran
- Hipotesis disusun setelah melihat 4 periode in-sample. Satu-satunya bukti yang sah = blok v4 + paper forward.
- v3 in-sample tetap negatif (−0,075). Itu dicatat sekarang, tidak disembunyikan.
- Blok v4 juga dipakai PREREG_v4 (exit) dan PREREG_v6. Ketiganya menguji pertanyaan berbeda dan ambangnya
  sudah dikunci sebelum v4 dilihat, tapi pengujian berganda di blok yang sama menaikkan peluang lolos kebetulan.
- Ambang tidak boleh diubah setelah melihat hasil.

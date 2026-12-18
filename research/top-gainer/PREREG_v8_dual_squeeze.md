# Pra-registrasi v8: Dual Squeeze LONG (metode long Nanda) di semua koin

Status: **DIKUNCI 14 Des 2026, varian V3 dipilih Nanda ("Pakai V3").** Dikunci SEBELUM data blok v8 diunduh.
Perubahan dari draf awal hanya tiga baris di tabel aturan (ditandai V3); alasannya di bagian estimasi n di bawah.
Kalau Nanda mengubah angka, file ini diubah SEBELUM unduhan blok v8, lalu dikunci ulang lewat commit baru.
Setelah uji jalan, tidak ada angka yang boleh berubah. Skrip: `v8_dual_squeeze.py`.

Sumber: ringkasan draf dari sesi Nanda tanggal 14 Des 2026. File drafnya tidak terbaca dari sesi riset ini. Ditambah
PEMAHAMAN_METODE.md (D3–D5, E1, F2).

## Hipotesis
- **H1**: long Dual Squeeze (varian V3) pada kandidat top gainer 24h punya expectancy > 0 DAN mengalahkan kontrol koin acak.
- **H2**: sama dengan H1, tapi hanya trade saat harga di atas EMA200 harian.

## Aturan (semua dari bar yang SUDAH selesai saat close bar 15m pemicu; tanpa lookahead)

| Bagian | Aturan | Angka |
|---|---|---|
| Universe | Semua Bitget USDT perpetual crypto (bukan RWA), data 1H ≥ 900 bar, umur ≥ 35 hari | — |
| Kandidat | Snapshot 07:00 WIB (close bar 1H 06:00 WIB). 24h% = close(T)/close(T−24j) − 1 | **20 teratas**, 24h% > 0 |
| Jendela pantau | Hari itu + hari berikutnya ("pantau ulang hari berikutnya") | **48 jam** dari 07:00 WIB |
| 4H | EMA21 > EMA200 dan RSI14 di rentang | RSI **50–65** (V3) |
| 1H | EMA21 > EMA200, RSI14 di rentang (V3: tanpa syarat jarak) | RSI **50–65** |
| 15m (bar sebelum pemicu) | EMA21 > EMA200, jarak ≤ batas, lebar BB(21, 1.5) persentil ≤ P dari 96 bar (24 jam), RSI14 di rentang | jarak **≤ 1,5%**, P **40**, RSI **50–65** (V3) |
| Pemicu 15m (E1 Nanda) | Candle hijau, close > EMA21, badan 0,2–1,0 × ATR14, volume ≥ X × rata-rata 20 bar sebelumnya | X **2,0** |
| SL awal | min(EMA200 15m, low terendah 12 bar 15m) − 0,2%; jarak SL 0,3–8% (di luar itu: lewati) | — |
| Exit | X1 di data 5m: SL+ aktif di +1,5R, trailing pivot 3, maks 72 jam, tanpa TP | sama dengan semua uji |
| Biaya | fee 0,06%/sisi + slip 0,05% | sama |
| Posisi | Satu trade per kandidat (pemicu pertama). Satu posisi aktif per simbol | — |
| H2 | Close candle 1D Bitget terakhir yang selesai > EMA200 1D. Koin dengan riwayat 1D < 200 hari: dikeluarkan dari H2 dan dilaporkan jumlahnya | — |

Catatan RSI 15m: diukur di bar SEBELUM pemicu. Candle pemicu dengan volume besar biasanya mendorong RSI 15m ke atas batas;
kalau diukur di bar pemicu, aturan hampir tidak pernah terpenuhi. Ini sesuai F2: RSI di rentang saat squeeze, lalu mulai naik.

Tidak ada gerbang BTC (C5 Nanda: BTC sideways tidak otomatis skip). Regime BTC dilaporkan deskriptif.

## Kontrol acak
Per hari: sampel acak (seed 7) dari koin yang memenuhi syarat universe tapi BUKAN kandidat, jumlahnya sama dengan
kandidat hari itu. Aturan, jendela pantau, dan exit sama. Jawabannya: apakah daftar top gainer lebih baik dari koin acak.

## Blok uji: v8 (belum pernah dipakai)
- Data 1H: 11 Agu 2025 – 29 Nov 2025 (110 hari). Hari kandidat: ±15 Sep – 24 Nov 2025.
- Kandidat terakhir 24 Nov agar exit terlama (48 + 72 jam) tidak masuk blok v4 (mulai 29 Nov 2025).
- Tidak tumpang-tindih dengan jendela trade v3–v7: v4 Nov 2025–Feb 2026, v3 Feb–Apr, oos Apr–Jul, fresh Jul–Sep,
  disc Sep–Des 2026. Data 1H 25 Okt–28 Nov 2025 pernah diunduh sebagai pemanasan indikator blok v4, tapi tidak ada
  trade atau hasil R dari rentang itu yang pernah dihitung.
- 1D: 400 hari ke belakang dari 29 Nov 2025 (untuk EMA200 harian).
- Dijalankan SEKALI (`v8_dual_squeeze.py test` menolak jalan kedua).

## Vonis (per hipotesis)
- n < 30 → **BELUM CUKUP DATA** (tidak ada kesimpulan).
- **LOLOS** (ambang usulan Nanda): exp > 0 DAN exp > exp kontrol.
- **LOLOS + LAYAK DIPASANG** (ambang standar semua uji sebelumnya): juga exp > +0,10R, PF ≥ 1,2, total tanpa top-3 > 0,
  maxDD ≤ 20R, n ≥ 60.
- Selain itu **GAGAL**.

Kenapa dua tingkat: exp > 0 saja terlalu longgar. Exp +0,01R di backtest bisa jadi negatif di live
(slip lebih besar, eksekusi manual). Jadi "LOLOS" artinya ide ini layak didalami; "LAYAK DIPASANG" artinya boleh
masuk Hunter (tetap paper dulu).

## Deskriptif (tidak menentukan vonis)
Per bulan, per kelompok 24h% (0–5, 5–15, 15–30, ≥30%), dan status gugur kandidat (tanpa sinyal / data kurang).

## Belum dimasukkan (butuh definisi angka dari Nanda dulu)
- **Kecepatan gerak 1% → 2%**: belum jelas diukur dari mana (open hari? harga 07:00?) dan dalam berapa menit.
- **Squeeze bertingkat 4H → 1H → 15m dalam urutan waktu**: versi ini mengecek ketiganya serentak, bukan berurutan.
Dua hal ini bisa jadi v8b setelah v8 selesai, dengan pra-registrasi sendiri dan blok uji lain.

## Risiko yang dicatat sekarang
1. **Survivorship bias**: universe = kontrak yang MASIH listing hari ini. Koin yang delisting antara Sep 2025 dan
   sekarang tidak ada di data (API publik Bitget tidak memberi candle kontrak yang sudah dihapus). Koin yang delisting
   sering pump lalu dump, jadi bias ini cenderung membuat hasil long terlihat LEBIH BAIK. Kontrol acak kena bias yang
   sama, jadi perbandingan kandidat vs kontrol lebih adil daripada angka exp mentah.
2. RSI 55–60 (draf awal) di 3 TF sekaligus terbukti terlalu ketat (0 sinyal); V3 memakai 50–65. Estimasi n dari blok lama (jumlah sinyal saja, tanpa
   exit/R) ada di bagian berikut, dihitung SEBELUM angka dikunci final oleh Nanda.
3. Long squeeze 5m BB(21, 1.5) sudah gagal di v0–v3 (−0,31R) dan long A1–A8 gagal di v5. v8 berbeda: kandidat
   top gainer 24h, squeeze di 15m (bukan 5m), tren 1H + 4H, RSI 50–65 multi-TF, pantau 48 jam.

## Estimasi n dari blok lama (jumlah sinyal saja, tanpa R)
Dihitung 14 Des 2026 di blok lama v3, oos, fresh, disc. Yang dihitung hanya apakah sinyal muncul; tidak ada exit
dan tidak ada R yang dihitung. Skrip funnel dan varian ada di catatan sesi; angka mentah di `hasil/v8_count_lama.json`.

**Aturan sesuai draf (V0): 0 sinyal dari 6.000 hari-kandidat** (4 blok × 1.500). Kontrol acak: 4 sinyal.

Penyebab (sampel 500 kandidat fresh, kumulatif):

| Syarat | Kandidat yang lolos minimal 1 bar dalam 48 jam |
|---|---|
| 15m EMA21 > EMA200, jarak ≤ 1,5% | 414 |
| + BB 15m persentil ≤ 40 | 315 |
| + RSI 15m 55–60 | 203 |
| + pemicu 15m | 32 |
| + 1H EMA21 > EMA200, jarak ≤ 1,5% | **1** |

Top gainer yang baru naik puluhan persen hampir selalu punya EMA21 1H jauh di atas EMA200. Squeeze 1H dan squeeze 15m
praktis tidak pernah terjadi bersamaan dalam 48 jam. RSI 55–60 di tiga TF sekaligus memotong sisanya.

Varian (sampel 1/2 kandidat fresh + disc, 1.494 kandidat; estimasi sinyal per blok 75 hari, SEBELUM dedupe):

| Varian | Sinyal | Estimasi n per blok |
|---|---|---|
| V0 sesuai draf (1H jarak ≤ 1,5%, RSI 55–60) | 0 | 0 |
| V1 1H tanpa syarat jarak, RSI 55–60 | 4 | 4 |
| V2 1H jarak ≤ 3%, RSI 55–60 | 0 | 0 |
| **V3 1H tanpa syarat jarak, RSI 50–65** | **86** | **±86** |
| V4 V1 + pantau 72 jam | 5 | 5 |
| V5 1H jarak ≤ 3%, RSI 50–65 | 18 | 18 |

Hanya V3 yang bisa mencapai n ≥ 30 (H1). H2 (di atas EMA200 harian) akan memotong lagi, jadi H2 kemungkinan
BELUM CUKUP DATA di varian mana pun kecuali V3.

**Keputusan Nanda (14 Des 2026, 08:41 UTC): "Pakai V3".** Dipilih berdasarkan jumlah sinyal saja (bukan hasil R),
jadi tidak melanggar pra-registrasi. Ambang lain tidak berubah.

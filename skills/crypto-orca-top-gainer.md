# Skill: Orca Top Gainer Hunter (metode Nanda)
Status: **Aturan inti terkumpul (9 Des 2026).** Sisa ❓ = angka ambang yang akan diukur Sebastian dari data.
Sumber: pengalaman Nanda. Ditemukan saat emas meledak di Q1, lalu dipakai di crypto (Bitget futures).
Gaya: hold intraday (seharian), BUKAN scalping. Exit lewat SL+ yang mengikuti harga.
Tujuan bot: Sebastian memakai metode ini dengan transaksi lebih banyak; jurnalnya jadi bahan belajar & evolusi metode.

## 1. Waktu & pemilihan kandidat (dijawab 9 Des 2026)
- Scan kandidat: **06:00–06:50 WIB**.
- Sekitar **07:00 WIB** kandidat mulai "meluncur" pelan (baru naik beberapa %), lalu sebagian tiba-tiba meledak.
- Ledakan tipikal: **≥ 40%**; jarang tapi ada: **100%+**.
- Catatan teknis Claude: 07:00 WIB = 00:00 UTC = **pergantian candle harian & reset statistik "24h/hari ini" di banyak exchange**. Kemungkinan besar ini bukan kebetulan → diuji di backtest.

## 2. Hipotesis "uang besar" (BELUM terbukti — Nanda belum sempat cek volume)
- Pergerakan besar dimainkan **lebih dari satu pemain besar** (perkiraan ±3 whale) di satu koin.
- Mereka menaruh posisi **pelan-pelan** (akumulasi bertahap), bukan sekali hantam.
- Yang bisa diukur Sebastian untuk membuktikan/menolak:
  - volume per jam vs rata-rata 7–30 hari
  - open interest (OI) naik sebelum harga naik
  - funding rate (crowded atau belum)
  - rasio taker buy vs taker sell
  - jumlah & ukuran transaksi besar (bila data tersedia)
- Kalau terbukti → jadi FILTER entry (contoh: "OI naik X% sebelum 07:00"). Kalau tidak → dibuang. Diputuskan dengan data.

## 3. Deteksi kandidat (dijawab 9 Des 2026)
- Tempat: top gainer Bitget (crypto + futures saham sesi pagi), jam 06:00–06:50 WIB.
- Tanda: 1–2+ koin yang geraknya "seperti orang gila" sebelum 07:00 → biasanya meledak (cepat atau tahan seharian; kadang jadi tren mingguan).
- Pemicu lolos: naik **±1% lalu dalam hitungan detik–menit jadi 2%+** (kecepatan, bukan cuma besar %).
- Fokus: **mid–low cap**. Big cap jarang lolos karena geraknya 0.x% (rally jarang >10%).
- Pola lanjutan: setelah koreksi pertama, gelombang berikutnya lebih kalem lalu meledak lagi (hari sama / besok / minggu sama) → kandidat dipantau ulang berkala.
- Hindari: sudah naik tinggi (KECUALI RSI TF besar masih ada ruang), listing baru (EMA TF besar belum terbentuk), volume (belum pernah dicek manual → tugas Sebastian).

## 4. Timeframe
- Peta besar: **4H**. Cari kandidat dari **15m**, lalu cocokkan ke bawah.
- TF utama: 1H → 15m → 5m. **1m** hanya untuk melihat detail gerak tik.

## 5. EMA Squeeze (pola inti, istilah Nanda)
Setup: tren naik, EMA21 di atas EMA200, harga di atas EMA21 (bias naik). Harga koreksi menembus ke bawah EMA21 dan mendekati EMA200. Dua kondisi yang sama-sama disebut **squeeze**:
1. Harga menembus EMA200 TAPI **EMA21 tidak ikut menembus EMA200** → harga biasanya kembali ke atas.
2. Harga tidak menembus EMA200, harga kembali ke atas EMA21, dan **jarak EMA21–EMA200 sempit**.
Inti: EMA21 tidak pernah menembus EMA200, harga kembali ke atas EMA21.
- BUKAN squeeze (tanda lelah/patah): harga menembus EMA200 **dan EMA21 ikut menembus EMA200** di TF besar.
- ❓→Sebastian: "sempit" belum diukur. Usulan ukuran: jarak EMA21–EMA200 dalam satuan ATR atau % harga; nilai ambang ditemukan dari data.

## 6. Entry
- EMA sedang squeeze → **market order**.
- EMA masih lebar → tunggu sampai terjadi squeeze.
- Arah: **long** (berburu top gainer). Short hanya bila terbukti dengan data (pasar bearish serentak) → mode cermin, diaktifkan belakangan.

## 7. RSI multi-TF (evolusi metode)
- RSI = konfirmasi tren + ruang gerak, bukan sinyal overbought/oversold.
- RSI TF besar 55–60 → masih ada ruang ke ±70.
- RSI TF kecil < 50 → cek valid atau tidak dengan membandingkan ke TF besar (bisa tanda koreksi).
- **Konfigurasi "jackpot":** RSI 4H, 1H, 15m di kisaran 55–60 DAN RSI 5m mulai naik di atas 50–55 → biasanya waktunya rally.
- Pola perbandingan RSI TF besar vs kecil juga dipakai untuk menebak: top gainer hanya hari ini, atau akan jadi lagi dalam waktu dekat.
- Tambahan dari Sebastian (diuji, bukan langsung dipakai): volume relatif, OI, funding, taker buy/sell.

## 8. Stop loss & ukuran posisi (DIKOREKSI 9 Des 2026)
- SL awal: swing low terdekat 5m atau di bawah EMA200, plus ruang napas.
- **Leverage = alat pengatur risiko, BUKAN pembesar modal.** Margin per trade tetap (±$3), risiko di SL tetap (±$1 pada tier modal ini). Leverage dipilih supaya kerugian di SL = risiko yang ditentukan.
- Rumus: `leverage = risiko$ / (margin$ × jarak_SL%)`. Contoh: margin $3, risiko $1, SL 0.33% → leverage ±100x. SL 1.67% → ±20x.
- Konsekuensi otomatis: margin $3 vs risiko $1 → likuidasi kira-kira 3× lebih jauh dari SL. **Struktur ini sudah melindungi dari likuidasi** selama margin ≈ 3× risiko.
- Batas yang dijaga Sebastian: (a) margin ≥ ±2.5× risiko (contoh pelanggaran: BTC short 100x margin ±$1.40, risiko $1.29, kena SL di -91.94% ROE, nyaris likuidasi), (b) fee dihitung dalam risiko (lihat bawah).
- **Temuan dari data:** fee taker pulang-pergi (±0.12% dari nilai posisi) ikut masuk ke kerugian SL. Makin sempit SL / makin besar leverage, makin besar porsi fee:
  - AAPL 100x: harga -0.245% → rugi harga ±$0.68 + fee ±$0.33 = $1.01 (fee ±1/3 kerugian)
  - BTC 100x: harga +0.80% → rugi ±$1.12 + fee ±$0.17 = $1.29
  → Sebastian menghitung leverage memakai `jarak_SL% + 0.12%`, supaya total rugi tetap $1 termasuk fee.
- Rekam disiplin SL (15 trade rugi, 9 Des 2026): rata-rata **$0.97**; 13/15 ≤ $1.10. Pengecualian: SOXL $2.11 (tier modal lebih tinggi, sudah diturunkan lagi) dan BTC $1.29.

## 9. SL+ (trailing)
- Mulai digeser saat profit ±50% ROE (modal kecil; makin besar modal, ambang % makin kecil).
- Digeser ke swing low atau di bawah EMA200, tergantung pola harga.
- Catatan Claude: ROE% bergantung leverage. Untuk bot diterjemahkan ke **kelipatan R** (profit dibagi risiko awal), contoh: mulai geser saat +2R. Nilai pastinya dicari dari data.

## 10. Tanda "lelah" (exhaustion)
- Harga gagal menembus high terdekat, atau hanya menyentuh lalu menyisakan **ekor atas panjang** (bahkan tidak sampai menyentuh).
- EMA di semua TF **melebar** → pasti terjadi rata-rata kembali:
  - **Masih kuat:** harga datar, **EMA200 yang naik mendekati harga**.
  - **Lelah:** **harga yang turun mendekati EMA200**.
- Konfirmasi patah: harga tembus EMA200 DAN EMA21 ikut tembus EMA200 di TF besar (bukan squeeze).
- Pengakuan Nanda: sebagai manusia sering "kegocek" di bagian ini → kandidat utama perbaikan lewat data.

## 11. Exit
- **Tidak ada take profit.** Let the profit run; keluar hanya lewat SL+ / tanda lelah. Tidak suka ambil profit setengah-setengah.

## 12. Rekam jejak
- XAU Q1: ±Rp60 juta dari metode ini (80–90% ditarik, sisa jadi modal). Akar metode: ledakan XAU Q1 → pola serupa muncul hampir tiap hari di top gainer crypto.
- Sampel futures saham Bitget 9 Des 2026 (9 trade, dipilih Nanda sebagai terbaik/terburuk, BUKAN sampel acak):

| Pair | Arah | Lev | Entry | Close | P/L USDT |
|---|---|---|---|---|---|
| AAPL | Long | 100x | 346.88 | 346.03 | -1.0124 |
| SOXL | Short | 20x | 96.30 | 98.27 | -2.1053 |
| SOXL | Short | 20x | 105.69 | 107.04 | -1.6390 |
| SAMSUNG | Short | 20x | 155.69 | 157.29 | -0.8935 |
| GFS | Long | 20x | 49.131 | 47.803 | -1.0952 |
| SOXS | Long | 20x | 39.643 | 44.270 | +4.4850 |
| MU | Short | 50x | 936.59 | 899.23 | +5.5216 |
| KORU | Short | 20x | 13.617 | 10.933 | +11.5633 |
| RKLB | Short | 20x | 54.92 | 51.99 | +3.0398 |

Ringkasan: 4/9 menang (44%), total +17.86 USDT, rata-rata menang 6.15 vs rugi 1.35 (±4.6:1), profit factor ±3.65.

## 13. Aturan backtest (dikunci Claude)
- Kandidat dipilih memakai data **sampai 06:50 WIB saja** (as-of), BUKAN daftar top gainer akhir hari (lookahead bias).
- Fee taker + slippage dimasukkan; koin baru listing & volume sangat kecil dicatat terpisah.
- Ambang lolos ditetapkan sebelum melihat hasil.

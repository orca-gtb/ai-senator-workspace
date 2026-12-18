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

## 4b. Membaca tren & rezim (dijawab Nanda 10 Des 2026)
- Urutan cek: **4H → 1H → 15m**, digabung. Tren dibaca di TF besar; TF kecil dipakai untuk menangkap momentum pertama yang didukung pola chart.
- Struktur pasar: HH/HL (naik) vs LH/LL (turun), **ditafsirkan berdasarkan posisi harga terhadap EMA21 dan EMA200 (utama EMA200)**.
- BTC sideways: tidak otomatis skip. Tergantung ada/tidak token yang rally dan masih memenuhi kriteria kandidat top gainer.
- Status data: v1 membuktikan hasil ikut rezim BTC (RESULTS_v1.md). v2 menguji filter BTC 4H vs EMA200 (PREREG_v2.md).
  Aturan Nanda di atas (keselarasan EMA200 koin di 4H/1H/15m + struktur) = kandidat v3, wajib diuji di periode baru.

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
- Arah: **dua arah** (dikoreksi 10 Des 2026: "berlaku untuk tren turun juga"; riwayat Nanda memuat short AXS/BTC). Long tetap fokus utama top gainer.
- Entry BUKAN instan saat candle pertama meledak: entry saat **pola squeeze selesai** dan semua aturan cocok (dikoreksi 10 Des 2026).

## 6b. Squeeze 2: Bollinger Band (21, 1.5) — "duo combo" (ditambahkan 10 Des 2026)
- Setting: **BB periode 21, deviasi 1.5**. Opsi untuk day trade/scalping, tergantung koin.
- **Duo combo** = EMA21 & EMA200 merapat (squeeze 1) **dan** BB ikut menyempit (squeeze 2) → biasanya meledak.
- Urutan khas di 5m: EMA21 (tadinya di bawah EMA200) cross naik; biasanya candle menembus EMA200 duluan → harga koreksi ke EMA21/EMA200 → squeeze + BB menyempit → ledakan. Cermin untuk short.
- Hierarki TF: TF besar lebih kuat (4H > 1H, 15m > 5m). Pengecualian: TF besar sedang tren dan ada **1 candle volume ramai**, lalu **koreksi tidak dalam** → cari posisi di TF kecil (squeeze 5m) selama koreksi TF besar (contoh WET 4H, kotak merah, Okt–Nov 2026).
- **Anomali** (contoh IOTX 9 Des 2026 18:40 WIB): koin mati (volume ±$10/menit) tiba-tiba 1 candle 1m +56.6%, volume ±$591rb; 2 menit tertahan (koreksi dangkal) lalu kaki kedua +57% sampai 19:05, lalu candle -14% di 19:06. Tidak ada pola sebelumnya → hanya kaki kedua yang bisa ditangkap. Mesin lebih cocok dari manusia untuk ini (deteksi detik-an di 900 koin).

## 12b. Audit 16 trade crypto Nanda (5–17 Okt 2026), diukur Claude 10 Des 2026
Script: `research/top-gainer/explore/user_trades.py`. Diukur di 5m saat entry.

| Kelompok | n | Menang | Net USDT |
|---|---|---|---|
| Semua crypto | 16 | 3 (19%) | -2.52 |
| Entry saat EMA rapat (jarak EMA21–EMA200 ≤ 1.6%) | 6 | 2 | **+1.60** |
| Entry saat EMA sudah melebar (> 1.6%, BB di persentil 88–100) | 10 | 1 | **-4.13** |
| Entry pagi 07:32–09:59 WIB | 10 | 3 | **+2.17** |
| Entry sore/malam 16:34–22:45 WIB | 6 | 0 | **-4.69** |

- Rata-rata menang 2.11 vs rugi 0.68 (±3.1:1) → winrate impas ±24%; aktual 19%.
- Kesalahan entry utama: **mengejar** — masuk saat EMA sudah lebar (3.6–11.9%) dan harga 2.6–8.5% di atas EMA21 5m, padahal aturan sendiri: "EMA masih lebar → tunggu squeeze" dan "EMA melebar = lelah".
- Contoh buku teks: Q 13 Okt 07:55 (EMA21 baru cross EMA200, jarak -0.79%) → +36% dalam 24 jam, tertangkap +13.9%.
- Contoh mengejar: Q 13 Okt 16:34 (jarak 9.5%) → kena SL -1.9%, lalu harga naik +30.7%.
- n=16 → belum bukti statistik, tapi searah dengan hasil backtest v0.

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

## 14. Koreksi besar Nanda (10 Des 2026) — berlaku di atas poin lama
- **Arah:** dominan long. Short hanya saat market crash/bearish musiman (ikut alur), bukan dua arah sekaligus.
- **Kandidat:** daftar pasar diurut 24h% dari tertinggi sampai ±−3% (bukan daftar top gainer). Cek konteks 1D & 7D (turun dalam / habis rally lalu koreksi pagi). Nilai respon harga ke EMA & BB, bukan % koreksi.
- **Pemicu entry:** saat squeeze, setelah tanda akumulasi, **1 candle hijau pendek–sedang + volume besar** → entry. Jangan tunggu candle ledakan.
- **Cross EMA:** hanya untuk mulai memantau. Cross sekali setelah tren panjang → squeeze sesudahnya = "emas". Cross TIDAK dipakai untuk exit/sinyal.
- **Aliran uang:** butuh engine pelacak cashflow token 24/7 (volume, OI, taker buy/sell, funding).
- BTC sideways tetap boleh selama rule utama terpenuhi.

## 15. Tanda akumulasi (dibaca Claude dari 7 chart Nanda, dikonfirmasi Nanda 13 Des 2026: "Sudah benar")
Contoh: BTCUSDT 1m 9 Des (12.04–14.40, 17.12–19.40, 20.52–22.44 WIB) = squeeze pecah ke atas;
WETUSDT 4H/1H/15m 23 Okt–8 Nov = squeeze gagal lalu pecah ke bawah. Masih hipotesis sampai lolos uji (PREREG_v5).
- A1 Range sempit: harga bolak-balik di EMA21 dekat EMA200, BB(21,1.5) sangat sempit.
- A2 Volume mengering selama range, lalu satu lonjakan di candle pemicu.
- A3 Satu sapuan ke EMA200 tanpa EMA21 ikut tembus, tepat sebelum naik (squeeze tipe 1, §5).
- A4 Kemiringan EMA200 searah trade (naik untuk long). EMA200 datar/turun = squeeze cenderung pecah ke bawah.
- A5 TF besar searah (1H, 4H).
- A6 Likuiditas cukup (WET: perputaran 24j $3.09M, OI $177K = tipis).
- A7 Jam: BTC naik ±13.50, ±19.00, ±21.40 WIB (dekat buka sesi AS 21.30) → bandingkan dengan 3 jendela scan.
- A8 Sumbu raksasa 1 candle lalu koreksi dalam = bukan setup (pengecualian §6b hanya bila koreksi dangkal).

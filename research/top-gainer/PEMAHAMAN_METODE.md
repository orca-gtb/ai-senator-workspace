# Pemahaman Claude atas metode Orca (untuk dikoreksi Nanda)
Ditulis 10 Des 2026. Setiap poin bernomor supaya bisa dikoreksi per nomor. Kolom "Di backtest" = bagaimana poin itu
saat ini diterjemahkan ke mesin. ⚠️ = ada selisih antara ucapan Nanda dan versi mesin.

## A. Identitas metode
| No | Pemahaman | Di backtest |
|---|---|---|
| A1 | Nama: Orca Top Gainer Hunter. Akar: ledakan XAU Q1 (±Rp60 jt), pola serupa muncul hampir tiap hari di top gainer crypto | — |
| A2 | Gaya: hold intraday (seharian), bukan scalping. Kadang berlanjut jadi tren mingguan | Hold maks 72 jam |
| A3 | Dua arah. Long fokus utama, short juga berlaku (cermin) | Dua arah |
| A4 | Tujuan Sebastian: menjalankan metode ini tanpa emosi, lebih banyak peluang | — |

## B. Waktu & kandidat
| No | Pemahaman | Di backtest |
|---|---|---|
| B1 | Scan top gainer Bitget 06:00–06:50 WIB (crypto + futures saham sesi pagi) | Bar 1H 06:00 WIB |
| B2 | Pemicu: naik ±1% lalu dalam detik–menit jadi 2%+ — yang penting **kecepatan**, bukan cuma besar % | ⚠️ Hanya "gerak ≥2% dalam 1 jam"; kecepatan tidak diukur |
| B3 | Sekitar 07:00 WIB kandidat mulai meluncur pelan, sebagian meledak ≥40%, jarang 100%+ | — |
| B4 | Fokus mid–low cap; big cap jarang lolos | ⚠️ Semua 926 koin, tidak ada filter kapitalisasi |
| B5 | Hindari: sudah naik tinggi (kecuali RSI TF besar masih ada ruang), listing baru (EMA TF besar belum terbentuk) | RSI 4H ≥ 80 dilewati; riwayat ≥ 35 hari |
| B6 | Setelah koreksi pertama, gelombang berikut kalem lalu bisa meledak lagi (hari sama / besok / minggu sama) → kandidat dipantau ulang | ⚠️ Hanya dicari di hari yang sama (06:00–23:00 WIB) |
| B7 | Hipotesis "uang besar": ±3 whale akumulasi pelan-pelan. BELUM terbukti, perlu cek volume/OI/funding/taker buy | ⚠️ Belum diuji |

## C. Tren & timeframe
| No | Pemahaman | Di backtest |
|---|---|---|
| C1 | Urutan cek 4H → 1H → 15m, digabung. Tren dibaca di TF besar, TF kecil untuk momentum pertama + pola chart | v3: harga vs EMA200 di 4H/1H/15m harus searah |
| C2 | Struktur HH/HL vs LH/LL, ditafsirkan dari posisi harga vs EMA21 & EMA200 (utama EMA200) | v3: dua pivot terakhir 1H (fraktal 3 bar) |
| C3 | TF besar lebih kuat: 4H > 1H, 15m > 5m | — |
| C4 | Pengecualian: TF besar tren + 1 candle volume ramai + koreksi dangkal → cari squeeze di TF kecil selama koreksi (contoh WET 4H) | ⚠️ Belum dimodelkan khusus |
| C5 | BTC sideways tidak otomatis skip; tergantung ada token yang rally dan masih kandidat top gainer | v2: filter BTC 4H (gagal); v3: level koin |
| C6 | 1m hanya untuk melihat detail gerak | — |

## D. Pola inti: squeeze
| No | Pemahaman | Di backtest |
|---|---|---|
| D1 | Setup naik: EMA21 > EMA200, harga di atas EMA21. Harga koreksi ke bawah EMA21 mendekati EMA200 | EMA21 > EMA200 + low menyentuh EMA21 dalam 6 bar |
| D2 | Squeeze tipe 1: harga tembus EMA200 TAPI EMA21 tidak ikut tembus → harga biasanya kembali naik | ⚠️ Tidak dibedakan dari tipe 2 |
| D3 | Squeeze tipe 2: harga tidak tembus EMA200, kembali ke atas EMA21, jarak EMA21–EMA200 sempit | Jarak EMA ≤ G (0.5/1/1.5%) |
| D4 | BUKAN squeeze (patah): harga tembus EMA200 DAN EMA21 ikut tembus EMA200 di TF besar | Implisit (syarat EMA21 > EMA200) |
| D5 | Squeeze 2: BB(21, 1.5) menyempit. "Duo combo" = EMA rapat + BB sempit → biasanya meledak | Lebar BB persentil ≤ P dari 12 jam |
| D6 | Urutan khas 5m: EMA21 cross naik EMA200 → candle tembus EMA200 duluan → koreksi ke EMA21/200 → squeeze + BB sempit → ledakan | Opsi A: cross ≤ 6 jam sebelumnya |
| D7 | Anomali (IOTX): tanpa pola sebelumnya → tetap tunggu EMA & BB squeeze; hanya kaki kedua yang bisa ditangkap | — |

## E. Entry
| No | Pemahaman | Di backtest |
|---|---|---|
| E1 | Entry saat pola squeeze **selesai** dan semua aturan cocok, bukan di candle pertama yang meledak | Close candle pemicu: tembus BB atas + volume ≥ V× rata-rata |
| E2 | EMA masih lebar → tunggu squeeze. EMA lebar = mengejar = salah (terbukti di audit 16 trade) | Jarak EMA ≤ G |
| E3 | Order: market saat squeeze | Market (taker) + slippage |
| E4 | Anomali yang turun lalu mantul kuat → boleh entry kalau didukung volume dan RSI | ⚠️ Belum dimodelkan |

## F. RSI multi-TF
| No | Pemahaman | Di backtest |
|---|---|---|
| F1 | RSI = konfirmasi tren + ruang gerak, bukan overbought/oversold | — |
| F2 | "Jackpot": RSI 4H, 1H, 15m di 55–60 DAN RSI 5m mulai naik di atas 50–55 | ⚠️ Disederhanakan: RSI 15m & 1H di 50–70 (opsi RS). RSI 4H dan 5m tidak dipakai |
| F3 | RSI TF kecil < 50 dicek ke TF besar (bisa cuma koreksi) | — |
| F4 | Perbandingan RSI TF besar vs kecil dipakai menebak: top gainer sekali, atau berulang | ⚠️ Belum dimodelkan |

## G. SL, ukuran posisi, exit
| No | Pemahaman | Di backtest |
|---|---|---|
| G1 | SL awal: swing low terdekat 5m atau di bawah EMA200, plus ruang napas | min(low 12 bar, EMA200) × 0.998 |
| G2 | Leverage = pengatur risiko. Margin tetap (±$3), risiko tetap (±$1). leverage = risiko / (margin × jarak SL) | Risiko 1R, ukuran memperhitungkan fee |
| G3 | SL+ mulai digeser di ±50% ROE, ke swing low atau di bawah EMA200 | ⚠️ Mulai di +1.5R, ke low 12 bar 5m (bukan swing low/EMA200) |
| G4 | Tidak ada take profit. Let profit run. Tidak ambil setengah | Sama |
| G5 | Lelah: gagal tembus high / ekor atas panjang; EMA semua TF melebar; harga turun mendekati EMA200 (bukan EMA200 naik mendekati harga) | ⚠️ Disederhanakan: EMA21 15m cross EMA200 15m |
| G6 | Pengakuan: sering "kegocek" di bagian lelah | — |

## H. Disiplin (dari data)
| No | Pemahaman |
|---|---|
| H1 | Entry pagi (07:32–09:59 WIB) +2.17 USDT; sore/malam 0 dari 6 menang, −4.69 → entry malam = kebocoran |
| H2 | Mengejar (EMA sudah lebar) = sumber rugi terbesar |
| H3 | Disiplin SL bagus: rata-rata rugi $0.97 dari target $1 |

## I. Selisih penting antara metode dan backtest (kandidat perbaikan, butuh konfirmasi Nanda)
1. B2 kecepatan gerak (1% → 2% dalam menit) belum diukur.
2. B4 filter mid–low cap belum ada.
3. B6 pemantauan ulang kandidat di hari berikutnya belum ada.
4. F2 konfigurasi RSI "jackpot" belum diuji persis.
5. G3/G5 trailing dan tanda lelah versi mesin lebih kasar dari versi Nanda.

## J. Koreksi Nanda (10 Des 2026) — MENGGANTIKAN poin terkait di atas
| No | Koreksi |
|---|---|
| A3 | Bukan dua arah sekaligus. **Dominan long** (top gainer hunter). Short hanya saat market crash/bearish musiman, ikut alur. Hedge dua arah tidak untuk modal kecil. |
| B2 | Kandidat **bukan dari daftar top gainer 06:00**. Dari daftar pasar, urut **24h%** dari tertinggi sampai ±**−3%**. Lalu cek konteks 1 hari & 7 hari: sedang turun dalam, atau habis rally lalu pagi ini koreksi. Kenaikan 1–5% dalam 10–30 menit biasanya diikuti koreksi; dalamnya koreksi tergantung kapitalisasi. Yang dilihat bukan % koreksinya, tapi **respon harga ke EMA dan BB**. |
| B6 | Uji: setelah jadi top gainer, apakah koin naik lagi di hari-hari minggu yang sama. |
| B7 | Bukan soal "3 whale". Intinya **aliran uang (cashflow)** ke token → perlu engine pelacak aliran uang live 24/7. |
| C5 | BTC sideways boleh, **selama rule metode utama terpenuhi**. |
| E1 | **Jangan tunggu candle meledak.** Saat squeeze ada tanda akumulasi lalu muncul **1 candle hijau pendek–sedang dengan volume besar** → entry di situ. (Versi mesin v1/v2 SALAH: menunggu close di atas BB atas = candle ledakan.) |
| G5 | **Cross EMA = musuh metode ini.** Cross hanya penanda MULAI pemantauan: cross terjadi setelah tren panjang, dan kalau cross terjadi **sekali** (tidak bolak-balik), squeeze sesudahnya mengandung "emas". Exit berbasis cross (v1/v2) SALAH. |
| Profil | Rugi selalu kecil & tetap; profit dibiarkan lari, minimal 1:1, bisa ratusan persen. |

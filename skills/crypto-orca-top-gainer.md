# Skill: Orca Top Gainer Hunter (metode Nanda)
Status: **DRAF — sedang dikunci lewat tanya-jawab.** Bagian ❓ belum dijawab.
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

## 3. Entry ❓
- Timeframe entry?
- Langsung beli saat mulai meluncur, atau tunggu koreksi? Koreksi ke mana?
- Syarat minimal: sudah naik berapa % saat masuk? Maksimal (sudah terlambat) berapa %?
- EMA 21/200 & RSI dipakai atau tidak?
- Long saja?

## 4. SL awal & SL+ (inti metode) ❓
- SL awal di mana?
- Kapan mulai digeser jadi SL+ (profit terkunci)?
- Digeser berdasarkan apa (swing low TF berapa / EMA / %)?
- "Kelelahan" = harga kena SL+ yang ditaruh di batas yang menurut Nanda berarti momentum habis. Patokannya apa?

## 5. Penutupan & risiko ❓
- Selain kena SL+: tutup jam berapa / kondisi apa?
- Leverage, risiko per trade (% modal), maks koin bersamaan?

## 6. Rekam jejak manual ❓
- Kira-kira jumlah trade, winrate, RR. Contoh trade terbaik & terburuk.

## 7. Aturan backtest (dikunci Claude)
- Kandidat dipilih memakai data **sampai 06:50 WIB saja** (as-of), BUKAN daftar top gainer akhir hari (lookahead bias).
- Fee taker + slippage dimasukkan; koin baru listing & volume sangat kecil dicatat terpisah.
- Ambang lolos ditetapkan sebelum melihat hasil.

# Rencana: Sebastian Crypto (Agent Investor + Trader)

> Status: **DISETUJUI dengan penyesuaian (lihat bagian 8).** Draf awal 9 Des 2026.
> Mulai: setelah proyek YouTube World History selesai.
> Ritme: bertahap, satu fase selesai baru lanjut. Tanpa deadline kaku.

## 1. Tujuan akhir

Sebastian mengelola crypto sendiri: sebagian **investasi jangka panjang** (DCA), sebagian **trading** dengan metode yang sudah terbukti.
Nanda fokus ke forex (XAU + pair USD); crypto cukup dipantau lewat laporan Telegram.

## 2. Prinsip yang tidak boleh dilanggar

| # | Prinsip | Alasan |
|---|---|---|
| P1 | Metode wajib lolos backtest dengan angka sebelum menyentuh uang | Kebanyakan metode YouTube tidak punya edge; contoh di video dipilih-pilih |
| P2 | Hanya aturan yang bisa ditulis sebagai rumus yang diotomatiskan | "Struktur terlihat kuat" tidak bisa dites dan tidak bisa dieksekusi bot |
| P3 | **Mesin aturan** yang memutuskan entry/SL/TP/lot. AI (Gemini) hanya menjelaskan | Keputusan model bahasa tidak konsisten dan tidak bisa di-backtest |
| P4 | API key exchange **tanpa izin withdraw** + whitelist IP | Kalau key bocor, dana tidak bisa dibawa kabur |
| P5 | Batas risiko ditanam di kode, bukan janji | Bot berhenti sendiri saat batas tembus |
| P6 | Metode yang gagal diuji = dibuang, bukan "diakali" sampai hasilnya bagus | Mencegah overfitting (cocok di masa lalu, gagal di masa depan) |
| P7 | Skill disimpan sebagai file di repo | Claude tidak punya memori antar sesi; file = ingatan permanen tim |

## 3. Fase

### Fase 0: Bahan & ekstraksi aturan (tanpa kode)
**Nanda:** transkrip 1 metode YouTube → teks → kirim ke Claude. Mulai dari SATU metode yang paling jelas aturannya.
**Claude:** ubah jadi aturan tertulis memakai template di bagian 5. Bagian yang ambigu ditandai `❓` dan ditanyakan.
**Output:** `skills/crypto-<nama-metode>.md`
**Selesai bila:** semua aturan entry/exit/SL/TP/risk bisa ditulis tanpa kata "kira-kira", "terlihat", "biasanya".

### Fase 1: Backtest (tanpa uang)
- Data historis BTC/ETH (+ pair lain sesuai metode), minimal 2 tahun, mencakup pasar naik, turun, dan sideways.
- Fee + slippage realistis dimasukkan.
- Uji di beberapa periode terpisah (bukan satu rentang yang hasilnya bagus).

**Ambang lolos usulan** (disepakati sebelum lihat hasil, tidak boleh diubah setelahnya):

| Metrik | Minimal |
|---|---|
| Jumlah trade | ≥ 100 |
| Profit factor (setelah fee) | ≥ 1.3 |
| Max drawdown | ≤ 20% |
| Periode profit | ≥ 2 dari 3 periode uji |
| Expectancy per trade | > 0 setelah fee |

**Output:** laporan backtest (tabel + kurva equity) di repo.
**Gagal:** metode diarsipkan beserta alasannya → kembali ke Fase 0 dengan metode lain.

### Fase 2: Paper trading (uang virtual, harga live)
- 4–8 minggu. Sebastian kirim sinyal, entry, exit, P/L virtual ke Telegram seperti trade sungguhan.
- Bandingkan dengan backtest: winrate, RR, drawdown.

**Lolos bila:** hasil tidak lebih buruk >30% dari backtest DAN tidak ada bug eksekusi (order dobel, SL tidak terpasang, dll).

### Fase 3: Ujian modal kecil (uang asli)
- Modal yang **siap hilang 100%**. Nominal ditentukan Nanda.
- Pengaman wajib sebelum mulai:

| Pengaman | Isi usulan |
|---|---|
| Risk per trade | ≤ 1% modal |
| Posisi terbuka maks | 2 |
| Rugi harian maks | 3% → bot berhenti sampai besok |
| Drawdown total maks | 15% → bot berhenti total, evaluasi manual |
| Leverage | Spot dulu. Futures hanya setelah lolos Fase 3 versi spot |
| Tombol darurat | `/stop` (tutup semua + matikan), `/pause`, `/resume` |
| Jurnal | Setiap order tercatat (Redis + Telegram + ekspor PDF mingguan) |

**Durasi:** minimal 3 bulan (selaras aturan roadmap Nanda: 3 bulan profit = naik fase).
**Lolos bila:** 3 bulan berturut-turut profit setelah fee, tanpa pelanggaran batas risiko.

### Fase 4: Investor + trader
- **Investor (DCA):** beli rutin terjadwal (misal mingguan) untuk aset inti (BTC/ETH), aturan rebalancing sederhana. Ini lebih aman diotomatiskan daripada trading → bisa dimulai lebih awal (paralel Fase 2) jika Nanda setuju.
- **Trader:** porsi modal naik bertahap (misal +25% per kuartal profit), tidak pernah lompat.
- Laporan ke Telegram: posisi, P/L, alokasi, drawdown, dibanding target.

## 4. Batas teknis (jujur)

| Hal | Kondisi sekarang | Dampak |
|---|---|---|
| Server | Vercel, cron per menit, proses ≤ 25 dtk | Cocok swing/intraday 1H–4H. **Tidak cocok scalping** |
| Data harga | Bitget (sudah dipakai Sebastian) | Exchange yang sama memudahkan eksekusi |
| Penyimpanan | Upstash Redis (dibagi dengan AlertBot) | Histori panjang backtest disimpan di file/repo, bukan Redis |
| Biaya | Saat ini Rp0 (tier gratis) | Scalping/websocket butuh server berbayar = keputusan terpisah |

## 5. Template skill (hasil Fase 0)

```
# Skill: <nama metode>
Sumber: <judul video / channel>
Pasar & timeframe: <BTCUSDT, 4H>
Tipe: trend / reversal / breakout / range

## Filter (kapan BOLEH trading)
- ...
## Entry LONG
- Syarat 1: ...
## Entry SHORT
- ...
## Stop loss
- ...
## Take profit / exit
- ...
## Risk & ukuran posisi
- ...
## Yang TIDAK bisa diotomatiskan (tetap keputusan manusia)
- ...
## ❓ Pertanyaan terbuka
- ...
```

## 6. Pembagian peran

| Siapa | Tugas |
|---|---|
| Nanda | Cari & transkrip metode, putuskan modal & batas rugi, menyetujui tiap naik fase |
| Claude | Ekstraksi aturan, backtest, kode Sebastian, review risiko, laporan jujur |
| Sebastian | Eksekusi aturan, pengaman otomatis, laporan Telegram |
| AI Senator lain | Second opinion metode (opsional) |

## 7. Keputusan yang dibutuhkan dari Nanda sebelum Fase 0

1. Setuju dengan prinsip P1–P7? (terutama P3: AI tidak memutuskan entry)
2. Exchange: Bitget atau lainnya?
3. Ambang lolos Fase 1: pakai usulan di atas atau diubah?
4. DCA investor dimulai paralel Fase 2, atau tunggu Fase 4?
5. Metode pertama yang mau diuji.

## 8. Keputusan Nanda (9 Des 2026)

| # | Keputusan | Dampak ke rencana |
|---|---|---|
| 1 | Sebastian **memberi saran entry + penjelasan**, Nanda yang eksekusi | Fase 3 = eksekusi MANUAL atas sinyal Sebastian. Auto-eksekusi baru dibahas setelah Fase 3 terbukti |
| 2 | Exchange: **Bitget** (crypto + futures saham [STOCK]/USDT) | Data & eksekusi satu tempat. Pair saham dipantau terutama jelang/selama sesi AS |
| 3 | Ambang lolos diserahkan ke Claude, menyesuaikan metode | Ditetapkan di file skill SEBELUM backtest, tidak diubah sesudahnya |
| 4 | DCA ditunda sampai **Fase 4** (modal sudah tumbuh) | Fokus awal 100% ke metode trading |
| 5 | Metode pertama: **Fabio Valentini** | Lihat catatan risiko di bawah |

### Catatan risiko metode Fabio Valentini (perlu dikonfirmasi dari transkrip)
- Dari yang diketahui umum, gayanya berbasis **order flow / volume profile / auction market theory** dan cenderung **scalping/intraday cepat** (aslinya di futures indeks AS). Detail persis harus dari transkrip, bukan asumsi.
- Order flow butuh data per-transaksi (delta, CVD, absorpsi, order book). **Cron per menit di Vercel tidak cukup** untuk eksekusi scalping. Opsi:
  a) Sebastian jadi **asisten konteks**: level volume profile (POC/VAH/VAL), sesi, bias; Nanda eksekusi dengan chart sendiri → bisa di infrastruktur sekarang.
  b) Mesin order flow real-time (websocket Bitget) di server terpisah → biaya & kompleksitas, keputusan nanti.
  Usulan: mulai (a), ukur nilainya, baru pertimbangkan (b).
- Futures saham [STOCK]/USDT di Bitget: likuiditas & volume profile kemungkinan bermakna terutama saat sesi AS buka (21:30/20:30 WIB tergantung DST). Di luar sesi bisa tipis → level kurang valid. Ini diuji, bukan diasumsikan.
- Scalping sensitif fee: ambang backtest untuk metode ini lebih ketat soal biaya (contoh: ≥300 trade, profit factor ≥1.2 SETELAH fee taker + slippage).

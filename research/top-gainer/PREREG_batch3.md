# Pra-registrasi Sebastian Lab — Batch 3

STATUS: DIKUNCI — 21 Des 2026, sebelum `lab_b3.py uji` dijalankan. Cek mekanik sudah dijalankan (jumlah sinyal, jendela, hold, jarak SL; tanpa angka R).

Disetujui Nanda 16 Des 2026 12.53 WIB; dikirim ulang 21 Des 2026 dengan tambahan exit stepped lock (X2) dan baseline kedua (demo #1 + stepped lock), karena di jurnal paper Desember 24 trade punya MFE ≥ 2R tapi rata-rata hanya terealisasi 1,44R dari MFE 2,98R. Backtest saja: tidak menyentuh produksi atau demo #1. Ambang, bobot, dan definisi di bawah tidak boleh diubah setelah hasil terlihat. Mesin: `lab_b3.py` (memakai data dan fungsi `lab_engine.py` Batch 1/2 tanpa perubahan).

Desain dari Nanda tidak menyebut beberapa detail operasional. Detail itu diisi di sini **sebelum** apa pun dijalankan, dan ditandai **[definisi]**.

## 1. Data dan waktu

- 4 blok Batch 1 digabung: 1 Feb – 31 Agu 2025, 15 Sep – 31 Des 2025, 1 Jan – 12 Feb 2026, 13 Feb – 30 Nov 2026 (654 hari). 1–14 Sep 2025 tidak termasuk (celah antar-blok Batch 1).
- **Semua data ini sudah pernah dilihat** (Batch 1 dan 2). Uji ini bukan out-of-sample. Bukti out-of-sample hanya dari demo bayangan.
- T0 = 00:00 UTC = 07.00 WIB. Jendela entry versi skor dan baseline: T0 < waktu entry ≤ T0 + 16 jam (07.00–23.00 WIB). Modul crash: 24 jam.
- Fee 0,12% pulang-pergi, slippage 0,05% per sisi (sama dengan Hunter dan Batch 1/2).

## 2. Kandidat harian

- **Long:** K0 Batch 1 = top 20 kenaikan 24 jam pada 07.00 WIB (umur koin ≥ 35 hari).
- **Short:** daftar short Batch 1 = bar 1H 06.00 WIB turun (o−l)/o ≥ 2% dan RSI 4H > 20.

## 3. Skor entry 0–10 (bobot tetap)

Dihitung pada setiap bar 5m yang sudah selesai (bar i, waktu keputusan = close bar i), hanya dengan data yang sudah selesai saat itu.

| Komponen | 2 poin | 1 poin | 0 poin |
|---|---|---|---|
| Kecepatan 1%→2% **[definisi]** | di bar 1H 06.00 WIB koin itu, harga bergerak dari +1% ke +2% (long: high vs open; short: low vs open, −1% ke −2%) dalam ≤ 15 menit (dari bar 5m pertama yang menyentuh 1% sampai bar 5m pertama yang menyentuh 2%) | ≤ 30 menit | lebih lambat atau tidak mencapai 2% |
| RSI 1H (bar 1H terakhir yang selesai) **[definisi]** | long 55–60, short 40–45 | long 50–55 atau 60–65; short 35–40 atau 45–50 | lainnya |
| Squeeze BB(21; 1,5) 15m: persentil lebar 96 bar 15m, bar 15m terakhir yang selesai **[definisi]** | ≤ 20 | ≤ 40 | > 40 |
| Volume relatif bar 5m i (volume ÷ rata-rata 20 bar sebelumnya) **[definisi]** | ≥ 3× | ≥ 2× | < 2× |
| Searah tren BTC 4H (bar 4H terakhir yang selesai) **[definisi]** | +1 jika close BTC 4H di sisi trade terhadap EMA200 4H, +1 jika EMA21 4H di sisi trade terhadap EMA50 4H | | |

**Pemicu [definisi]:** entry pada bar 5m pertama di jendela yang skornya ≥ S **dan** candle searah (long: close > open; short: close < open) **dan** jarak SL valid. Syarat candle searah ini bagian dari semua pemicu Hunter, bukan faktor baru.

## 4. Entry, SL, posisi

- Harga entry = close bar 5m pemicu (+ slippage).
- SL tetap = B0 Batch 1. Long: low terendah 12 bar (i−11..i) × 0,998. Short: maks(high tertinggi 12 bar, EMA200 5m) × 1,002. Jarak SL harus 0,3–8%, kalau tidak bar itu dilewati dan dicari bar berikutnya.
- **Maks 3 posisi bersamaan per versi** (long + short digabung untuk versi LS). Posisi memakai slot dari waktu entry sampai waktu exit.
- Sinyal diproses kronologis. Jika beberapa sinyal muncul di waktu yang sama, urutkan skor tertinggi dulu, lalu volume relatif, lalu nama koin **[definisi]**.
- Satu trade per koin per hari per versi. **[definisi]** Setiap koin-hari hanya punya satu sinyal per (arah, S): bar pertama yang memenuhi syarat. Jika saat itu slot penuh, sinyal dibuang dan tidak dicari ulang.

## 5. Arah

| Kode | Aturan |
|---|---|
| L | hanya long (kandidat long), tanpa gerbang BTC; tren BTC hanya masuk lewat skor |
| S | hanya short (kandidat short), tanpa gerbang BTC |
| LS | long hanya saat BTC 4H close > EMA200, short hanya saat di bawah |

## 6. Exit (hold maksimal 48 jam di ketiga varian)

- **X0 trailing ATR:** SL tetap sampai keuntungan bersih menyentuh +1R (pakai high/low bar). Mulai bar itu, stop = max(stop, high tertinggi sejak entry − 2 × ATR14 5m bar itu) untuk long (cermin untuk short). Stop tidak pernah dilonggarkan dan berlaku mulai bar berikutnya.
- **X1 TP tetap 2R:** TP di +2R bersih (setelah fee), SL tetap. Jika SL dan TP tersentuh di bar yang sama, dihitung SL.
- **X2 stepped lock:** SL awal tetap sampai keuntungan bersih maksimum (pakai high/low bar, setelah fee, sebelum slippage exit) menyentuh +2R. Setelah itu, jika keuntungan maksimum sudah mencapai k R utuh (k ≥ 2), stop dikunci di level harga +(k−1)R bersih: +2R → kunci +1R, +3R → kunci +2R, +4R → kunci +3R, dan seterusnya. **[definisi]** Level harga kunci L R = harga entry × (1 ± (L + N × fee)/N), cara hitung yang sama dengan TP 2R. Stop baru berlaku mulai bar berikutnya, tidak pernah dilonggarkan, tanpa TP, tanpa titik impas sebelum +2R.
- Hold maks 48 jam: keluar di close bar terakhir sebelum 48 jam. Gap melewati SL: keluar di open bar itu.

## 7. Versi (18) + modul crash

| Arah | S | Exit | Versi |
|---|---|---|---|
| L, S, LS | 6, 8 | X0, X1, X2 | 3 × 2 × 3 = 18 |

Versi LS dilaporkan dan diuji terpisah untuk trade long dan short. Jadi ada 24 baris uji: L 6, S 6, LS-long 6, LS-short 6.

**Modul hari crash (dilaporkan terpisah, 3 versi: X0, X1, X2):**
- 50 koin likuid per hari = top 50 kuote-volume 1H 30 hari sebelum hari itu, ≥ 200 bar 4H (sama dengan breadth Batch 1).
- Dicek pada setiap close 1H (24 jam). **Hari crash** jika ≥ 30% dari koin-koin itu (minimal 40 punya data) turun ≥ 5% dibanding close 4 jam sebelumnya.
- **[definisi]** Setelah pemicu crash, pemicu berikutnya baru boleh 24 jam kemudian.
- Entry di close bar 5m yang selesai tepat di close 1H pemicu. Hitung skor short untuk ke-50 koin di bar itu. Kecepatan dihitung di bar 1H yang baru selesai. Syarat candle searah tidak dipakai.
- Ambil 3 skor short tertinggi dengan SL valid (B0 short), seri dipecah oleh penurunan 4 jam terbesar. Jika yang valid kurang dari 3, ambil 1–2.
- Exit X0, X1, atau X2, hold 48 jam. Slot terpisah dari versi lain.

## 8. Baseline: Hunter demo #1 (dua varian exit, entry sama)

- **Baseline A — demo #1 apa adanya:** aturan PREREG_v3 / demo #1, tanpa batas posisi, tanpa skor.
- **Baseline B — demo #1 + stepped lock:** entry, kandidat, dan SL awal persis sama dengan baseline A; exit X1 v3 diganti X2 stepped lock (bagian 6). **[definisi]** Hold tetap 72 jam seperti demo #1, supaya selisih A vs B hanya berasal dari aturan SL+.
- Keduanya diuji dengan kriteria bagian 11 dan kontrolnya sendiri. Juga dilaporkan versi batas 3 posisi (deskriptif).
- **Deskriptif MFE [definisi]:** untuk trade baseline A, MFE bersih (R) sampai exit; dilaporkan jumlah trade MFE ≥ 2R, rata-rata MFE vs R terealisasi, dan perbandingan A vs B per kelompok MFE (< 1R, 1–2R, 2–3R, ≥ 3R).
- **Long:** kandidat bar 1H 06.00 WIB naik (h−o)/o ≥ 2% dan RSI 4H < 80; pemicu T0 + setup S1; SL min(low 12 bar, EMA200) × 0,998; exit X1 v3 (SL+ di +1,5R ke swing low fraktal 3, 72 jam); hanya saat BTC 4H > EMA200.
- **Short:** = Batch 1 A0B0C0D0E0 (T1 + S0 + X1, BTC 4H < EMA200, kandidat daftar short).

## 9. Kontrol

- Untuk tiap versi dan baseline: setiap hari, kandidat diganti koin acak dari koin eligible yang bukan kandidat arah itu, jumlahnya sama, lalu disimulasikan dengan aturan persis sama, termasuk skor dan batas 3 posisi.
- 5 seed (1–5), trade digabung. Selisih = exp versi − exp kontrol.
- **Modul crash:** pada setiap pemicu, 3 koin acak dari 50 koin likuid (SL valid), 5 seed.

## 10. Walk-forward per kuartal

Kuartal kalender menurut tanggal entry (WIB): 2025Q1 (Feb–Mar) s/d 2026Q4 (Okt–Nov), 8 kuartal.
- **Uji (dipakai kriteria):** hasil setiap versi per kuartal.
- **Walk-forward (deskriptif) [definisi]:** mulai kuartal ke-2, untuk tiap arah pilih versi (yang punya arah itu) dengan exp tertinggi di semua kuartal sebelumnya (minimal n 30). Catat hasilnya di kuartal berikutnya. Gabungan trade terpilih dilaporkan sebagai hasil walk-forward.

## 11. Kriteria LOLOS (per versi, long dan short terpisah; semua wajib)

| # | Kriteria | Ambang |
|---|---|---|
| 1 | n | ≥ 100 |
| 2 | Exp setelah fee | ≥ +0,15R |
| 3 | PF | ≥ 1,3 |
| 4 | Unggul kontrol | ≥ +0,15R per trade |
| 5 | maxDD (equity urut waktu entry) | ≤ 25R |
| 6 | Kuartal positif **[definisi: kuartal dengan ≥ 10 trade]** | ≥ 60% |
| 7 | Satu hari (tanggal entry WIB) | ≤ 15% total R |
| 8 | Satu bulan | ≤ 40% total R |

Kriteria 7 dan 8 otomatis gagal jika total R ≤ 0. Modul crash diuji dengan kriteria yang sama.

Label: **LOLOS** (8/8) hanya boleh lanjut ke demo bayangan paper ≥ 50 trade (pra-registrasi terpisah), bukan ke demo #1. Selain itu **GAGAL**.

## 12. Risiko yang dicatat sebelum uji

- **Multiple testing:** 24 baris versi + 3 crash + 4 baseline. Peluang ada satu baris lolos murni karena kebetulan tidak kecil. Karena itu jalur LOLOS hanya ke demo bayangan.
- Semua data sudah dilihat. Komponen skor (kecepatan, RSI 55–60, squeeze, BTC) berasal dari riset sebelumnya di data yang sama.
- Modul crash: perkiraan awal "belasan hari crash" salah. Cek mekanik sebelum kunci (tanpa angka R) menemukan **80 pemicu** dengan aturan bagian 7, jadi n maksimum ~240. Aturan tidak diubah. Catatan: jeda 24 jam bisa membuat gelombang crash kedua di hari yang sama terlewat (contoh 10 Okt 2025: pemicu 23.00 WIB, crash besar beberapa jam sesudahnya).
- Stepped lock tanpa titik impas sebelum +2R: trade yang sempat +1,5R lalu berbalik akan kena SL penuh (−1R), padahal di X1 v3 bisa tertutup sekitar impas. Jadi X2 bisa menambah R di trade besar tapi menguranginya di trade sedang. Itu yang diuji di baseline A vs B.
- MFE di jurnal paper dihitung kotor (sebelum fee); di sini MFE dihitung bersih.

## 14. Cek mekanik sebelum kunci (tanpa R)

Sinyal 318.978 baris (223.986 koin-hari eligible × arah × S). Baseline: 12.650 sinyal long (352 di koin naik ≥ 2%), 44.269 short. Crash: 80 pemicu, 21–50 koin per pemicu. Semua entry dalam jendela, exit ≥ entry, hold ≤ 48 jam (baseline B ≤ 72 jam), jarak SL 0,3–8%. Exit X2 dicek pada data sintetis (kunci +2R keluar 1,95R setelah slippage; gap lewat kunci keluar di open).

## 13. Cek jurnal paper Desember (deskriptif, setelah uji)

Jurnal Hunter `journal/hunter/2026-12.csv` (branch `hunter-journal`, 13–20 Des 2026, di luar jendela backtest). Untuk tiap trade: entry, SL awal, dan arah sama persis; exit dihitung ulang dengan X2 stepped lock (hold 72 jam) dari candle 5m publik Bitget. Dilaporkan R jurnal vs R stepped lock, total dan per kelompok MFE. Hanya deskriptif, n kecil, bukan bagian kriteria LOLOS.

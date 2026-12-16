# Pra-registrasi Sebastian Lab — Batch 2

STATUS: DIKUNCI — 2026-12-16, sebelum H1 dijalankan. Cek pra-penguncian hanya kalender rezim dan mekanik evaluasi (tanpa angka performa H1).

Disetujui Nanda 16 Des 2026 08.12 WIB ("Dua-duanya"). Ambang dan definisi di bawah tidak boleh diubah setelah hasil terlihat. Tidak ada faktor tambahan. Tidak ada kode produksi atau demo #1 yang disentuh.

## 1. Hipotesis

**H1 (satu-satunya uji seleksi):** modul short trade normal, versi tetap **A0B0C0D1E1** dari Batch 1, tanpa tuning ulang, hanya diambil pada hari ketika **BTC 1D close < EMA50 1D** (hari rezim-bear), punya edge setelah fee.

Versi A0B0C0D1E1 (definisi persis di `PREREG_batch1.md` dan `lab_engine.py` commit `0c52931`, tidak diubah):

| Faktor | Level | Arti |
|---|---|---|
| Kandidat | daftar short | bar 1H 06:00 WIB turun (o−l)/o ≥ 2% dan RSI 4H > 20 pada T0−1H |
| Trigger | T1+S0 | seperti Hunter short PREREG_v3 |
| A0 | entry di trigger | close bar 5m trigger |
| B0 | SL | maks(12 bar swing high, EMA200 5m) × 1,002 |
| C0 | filter | BTC 4H < EMA200 (bar 4H terakhir yang selesai) |
| D1 | exit | SL ke BE di +1R, trailing pivot mulai +2R, hold maks 72 jam |
| E1 | jendela | entry hanya 07.00–13.00 WIB |

Satu trade per koin per hari (sinyal valid pertama). Fee 0,12% pulang-pergi, slippage 0,05% per sisi.

## 2. Definisi rezim harian

- T0 = 00:00 UTC = 07.00 WIB.
- Candle 1D BTC = hari UTC, dibentuk dari 4H Bitget BTCUSDT (data mulai 1 Jan 2024, jadi EMA50 sudah panas jauh sebelum Feb 2025).
- EMA50 = EMA span 50 (pandas `ewm(span=50, adjust=False)`) atas close 1D.
- Hari T0 = **rezim-bear** jika close candle 1D yang selesai tepat di T0 (hari UTC sebelumnya) < EMA50 pada candle itu. Selain itu **rezim-bull**.
- Rezim ditetapkan per hari di T0 dan berlaku untuk semua trade hari itu.

## 3. Data

Semua blok Batch 1, digabung kronologis:

| Blok | Rentang T0 |
|---|---|
| Holdout-Bersih | 1 Feb – 31 Agu 2025 |
| Discovery | 15 Sep – 31 Des 2025 |
| Validation | 1 Jan – 12 Feb 2026 |
| Holdout | 13 Feb – 30 Nov 2026 |

1–14 Sep 2025 tidak termasuk (celah antar-blok di Batch 1).

**Peringatan kontaminasi (wajib dibaca bersama hasil):** semua blok ini sudah dilihat di Batch 1. Versi A0B0C0D1E1 dipilih di Validation dan sudah diamati di Holdout dan Holdout-Bersih. Ide filter BTC 1D < EMA50 muncul setelah melihat bahwa R Holdout terkonsentrasi di bulan crash. Jadi uji ini **bukan out-of-sample**. Ia hanya menjawab: apakah edge itu tetap ada saat dibatasi ke rezim-bear, dan apakah ia tersebar merata antar bulan. Bukti out-of-sample yang sebenarnya hanya datang dari demo bayangan (bagian 6).

## 4. Kontrol

- Sama dengan Batch 1: setiap hari rezim-bear, ambil koin acak dari koin eligible yang bukan kandidat short hari itu, jumlah sama dengan jumlah kandidat, aturan trade persis sama (versi + filter rezim).
- 5 seed (1–5), RNG `default_rng(seed × 1000 + 0)`, trade digabung.
- Selisih = exp kandidat − exp kontrol.

## 5. Kriteria LOLOS H1 (semua wajib)

| # | Kriteria | Ambang |
|---|---|---|
| 1 | Jumlah trade | n ≥ 80 |
| 2 | Expectancy setelah fee | exp ≥ +0,15R |
| 3 | Profit factor | PF ≥ 1,3 |
| 4 | Unggul dari kontrol koin acak | selisih ≥ +0,15R per trade |
| 5 | Max drawdown | ≤ 25R (equity diurutkan menurut waktu entry, semua blok digabung) |
| 6 | Konsistensi bulan | positif di ≥ 70% bulan rezim-bear yang punya ≥ 10 trade |
| 7 | Konsentrasi | tidak ada satu bulan > 40% total R (gagal otomatis jika total R ≤ 0) |

Bulan = bulan kalender dari T0. "Bulan rezim-bear" = bulan yang punya trade H1 (yaitu trade di hari rezim-bear).

Label: **LOLOS H1** jika 7/7, selain itu **GAGAL**.

## 6. Jika LOLOS

Demo bayangan (paper trade, tanpa uang dan tanpa menyentuh demo #1) minimal 50 trade dengan aturan persis sama sebelum diusulkan ke demo #1. Ambang demo bayangan ditetapkan di pra-registrasi terpisah sebelum demo bayangan dimulai.

## 7. Pendamping (deskriptif, bukan seleksi, tidak memengaruhi label)

1. Versi short yang sama pada hari **rezim-bull** (BTC 1D close ≥ EMA50): n, exp, PF, maxDD, kontrol, tabel bulanan.
2. Long Top Gainer Hunter **K2A0B0C1D0**: kandidat K2 (top 10 bar 1H 06:00 WIB), entry A0, SL B0, filter C1 (BTC 4H > EMA200), exit D0. Satu versi, semua hari (tanpa filter rezim 1D), tabel per bulan + kontrol.

## 8. Laporan

`RESULTS_batch2.md` di branch kerja: hasil per kriteria (n, exp, PF, maxDD, kontrol, tabel bulanan), pendamping, dan commit hash. Mesin: `lab_b2.py` (memakai `lab_engine.py` dan `lab_select.py` tanpa perubahan). Penjaga: `lab_b2.py` menolak jalan kalau pra-registrasi belum berstatus DIKUNCI, berkas berbeda dari HEAD, atau hasil sudah ada (uji hanya sekali).

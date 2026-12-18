# Pra-registrasi Sebastian Lab — Batch 1

STATUS: DIKUNCI — 2026-12-15, sebelum Validation, Holdout, dan Holdout-Bersih dibuka. Uji sampel Discovery (SOL, DOGE, WIF; cek invarian saja, bukan performa) lolos sebelum penguncian.

Ambang, aturan seleksi, dan definisi di bawah tidak boleh diubah setelah hasil terlihat.
- Kode: `lab_data.py`, `lab_engine.py`, `lab_select.py` (commit yang sama dengan berkas ini).
- `lab_select.py` menolak membuka val/hold/bersih kalau berkas ini atau mesinnya berbeda dari commit HEAD.
- Tiap tahap hanya bisa jalan sekali: hasilnya ditulis ke `hasil/lab_b1_<arm>_<tahap>.json`.

Sumber permintaan: Nanda, lewat sesi lain (15 Des 2026). Spesifikasinya ditulis ulang di sini secara operasional.
Ada beberapa tambahan dariku. Semuanya ditandai **[tambahan]** beserta alasannya.

## 1. Data dan periode

| Periode | Tanggal (hari WIB, mulai 07.00) | Status data |
|---|---|---|
| Discovery | 15 Sep – 31 Des 2025 | Boleh dilihat. Sebagian tumpang-tindih dengan blok v8 (15 Sep–24 Nov) dan v4 (29 Nov–31 Des). |
| Validation | 1 Jan – 12 Feb 2026 | **Sudah pernah dibuka** (blok v4: uji short v4/v6/v7, long v5). Dibuka sekali di riset ini. |
| Holdout | 13 Feb – 30 Nov 2026 | **Sudah pernah dibuka** (blok v3/oos/fresh/disc = data pembangunan modul short PREREG_v3, uji long v5). Dibuka sekali di riset ini. |
| **Holdout-Bersih [tambahan]** | 1 Feb – 31 Agu 2025 | Belum pernah dipakai riset mana pun. Dibuka sekali, paling akhir. |

**Alasan Holdout-Bersih:** Validation dan Holdout sudah dipakai untuk membangun modul short dan untuk menguji long. Kalau hanya itu yang dipakai, "PASS" di sana bisa menyesatkan. Split dan ambang Nanda tetap dipakai apa adanya. Holdout-Bersih hanya gerbang konfirmasi tambahan.

**Sumber data:** Bitget USDT-M perpetual, data publik.
- Universe: 463 simbol crypto non-RWA yang listing per 15 Des 2026.
- **Keterbatasan (diketahui sebelum uji):** koin yang sudah delisting tidak ada di data. Ini bias survivorship, paling besar di Holdout-Bersih (data tertua).

**Data yang dipakai:**
- 1H bursa (`data/lab/h1`) untuk kandidat, umur koin, RSI 1H/4H, rezim BTC, dan breadth.
- 5m kontinu: `data/lab/m5` (2025) plus `data/m5c` (Nov 2025–Des 2026).
- 1m untuk bar 06.00 WIB kandidat K0 (syarat K1).

**Satu hari kandidat:**
- Mulai T0 = 00.00 UTC = 07.00 WIB.
- Jendela pantau E0: keputusan entry dalam (T0, T0+16 jam], yaitu 07.00–23.00 WIB.
- Syarat umur koin: bar 1H pertama ≤ T0 − 35 hari.
- Pasangan koin-hari tanpa data 5m yang menutup [T0−6j, T0+16j] (≥90% bar) dikeluarkan dari kandidat maupun kontrol.

## 2. Eksekusi dan biaya (sama dengan mesin Hunter)

- Fee 0.12% pulang-pergi (0.06% per sisi). Slippage 0.05% per sisi, di entry dan semua exit.
- **Satuan R:** N = 1/(jarak SL + 0.0012); R = N × return − N × 0.0012.
- **Filter jarak SL:** 0.3%–8% dari harga entry. Kalau di luar rentang itu, pemicu dilewati dan pemindaian lanjut ke pemicu berikutnya.
- **Satu trade per koin per hari:** pemicu pertama yang lolos semua syarat (B jarak, C filter, E jendela).
- Tidak ada batas posisi bersamaan.
- Trade koin yang sama di hari berikutnya boleh tumpang-tindih (sama dengan mesin lama).
- **Entry close:** harga close bar 5m. SL dihitung dari 12 bar s/d bar entry.
- **Entry buy-stop (A0 long):** fill di max(open, level).
  - SL dihitung dari 12 bar sebelum bar fill.
  - Di bar fill hanya dicek SL (asumsi terburuk), tanpa kredit gerak menguntungkan.
- **Konflik intrabar:** kalau satu bar menyentuh SL dan target, SL dianggap kena dulu.

## 3. ARM 1 — LONG Top Gainer Hunter (prioritas)

Baseline = **K0 A0 B0 C0 D0** (metode inti Nanda, tanpa filter rezim). Total 3×3×2×4×3 = **216 versi**.

### K — kandidat (dihitung pada T0 dari 1H bursa)

| Kode | Definisi |
|---|---|
| K0 | Top 20 gain 24 jam pada 07.00 WIB: close bar 1H 23.00 UTC dibanding close 24 jam sebelumnya. |
| K1 | Anggota K0 yang, di bar 1H 06.00 WIB (23.00–00.00 UTC), naik dari +1% ke +2% (high 1m vs open bar) dalam ≤15 menit. |
| K2 | Top 10 gain bar 1H 06.00 WIB (close/open − 1). Tidak harus anggota K0. |

### A — entry (5m)

**A0** — 15m high breakout setelah squeeze:
- Setup: bar 15m yang sudah selesai, BB(21, 1.5), lebar = 3σ/mid, persentil lebar dalam 96 bar 15m (24 jam) ≤ 40.
- Buy-stop di high bar squeeze itu. Berlaku selama bar 15m berikutnya saja.
- Fill di bar 5m pertama yang high-nya melewati level itu.

**A1** — pullback ke EMA21 5m, lalu candle konfirmasi. Semua syarat ini harus terpenuhi:
- Low dalam 6 bar terakhir ≤ EMA21.
- Candle hijau.
- Close > EMA21.
- Volume quote ≥ 2× rata-rata 20 bar sebelumnya.
- Entry di close candle itu.

**A2** — A0, lalu tunggu konfirmasi:
- Setelah breakout A0, tunggu close 5m di atas level trigger, dalam ≤3 bar 5m (bar breakout ikut dihitung).
- Entry di close itu.

### B — SL awal

| Kode | Definisi |
|---|---|
| B0 | Low terendah 12 bar 5m × 0.998 |
| B1 | min(B0, entry − 1.5 × ATR14 5m) |

### C — filter, dicek pada waktu keputusan entry

| Kode | Definisi |
|---|---|
| C0 | Tanpa filter |
| C1 | Close bar 4H BTC terakhir yang selesai > EMA200 4H |
| C2 | RSI14 bar 1H koin terakhir yang selesai berada di 55–60 |
| C3 | C1 + C2 |

### D — exit (berlaku sama untuk ARM 2, dengan arah dibalik)

**D0:**
- Di ≥ +1.5R bersih, trailing aktif: SL digeser ke swing low 5m terkonfirmasi (fraktal 3 bar) × 0.998, minimal impas+biaya (entry × 1.0022).
- Tahan maksimal 72 jam. Tidak ada TP.

**D1:**
- Di ≥ +1R: SL ke impas+biaya.
- Di ≥ +2R: trailing seperti D0.
- Tahan maksimal 72 jam.

**D2:**
- Di +2R: tutup 50% posisi (harga level +2R, kena slippage).
- Sisanya: SL ke impas+biaya, lalu trailing seperti D0.
- Tahan maksimal 24 jam.

## 4. ARM 2 — SHORT modul trade normal

Basis: modul short demo #1 / PREREG_v3. Baseline = **A0 B0 C0 D0 E0**, yaitu persis modul short v3: T1 + S0 + X1, BTC bear. Total 3×3×4×3×2 = **216 versi**.

### Kandidat
Bar 1H 06.00 WIB dengan (open − low)/open ≥ 2%, dan RSI 4H koin > 20 (bar 4H yang selesai sebelum 06.00 WIB). Syarat umur ≥ 35 hari. Sama dengan v1/v3.

### Pemicu dasar (T1 + S0 PREREG_v3, 5m)
Semua syarat ini harus terpenuhi:
- EMA21 < EMA200.
- Jarak EMA ≤ 1.5%.
- Persentil lebar BB(21, 1.5) bar sebelumnya ≤ 40 (144 bar).
- High menyentuh EMA21 dalam 6 bar sebelumnya.
- Candle merah dengan close < EMA21.
- Badan candle 0.2–1.0 × ATR14.
- Volume ≥ 2× rata-rata.

### A — entry

| Kode | Definisi |
|---|---|
| A0 | Close bar pemicu |
| A1 | Bar berikutnya ditutup di bawah low bar pemicu → entry di close bar itu. Kalau tidak, pemicu dilewati. |
| A2 | Dalam ≤12 bar setelah pemicu: bar pertama yang high ≥ EMA21, merah, dan close < EMA21 → entry di close-nya. |

### B — SL awal

| Kode | Definisi |
|---|---|
| B0 | max(high 12 bar, EMA200 5m) × 1.002 |
| B1 | max(B0, entry + 1.5 × ATR14) |
| B2 | Swing high 1H terakhir yang terkonfirmasi (fraktal 2 bar) dan berada di atas entry × 1.002. Cari mundur ≤72 bar 1H. Kalau tidak ada, pemicu dilewati. |

### C — filter

| Kode | Definisi |
|---|---|
| C0 | BTC 4H close < EMA200 |
| C1 | C0 + breadth < 40% |
| C2 | C0 + RSI14 4H koin (bar terakhir yang selesai) ≤ 55 |
| C3 | C1 + C2 |

**Definisi breadth:** % dari 50 koin paling likuid yang close 4H-nya > EMA200 4H.
- Likuid = jumlah volume quote 1H selama 30 hari penuh sebelum hari itu.
- Koin harus punya ≥ 200 bar 4H.
- Dihitung ulang tiap hari.

### D — sama dengan ARM 1, arah dibalik

### E — jendela

| Kode | Definisi |
|---|---|
| E0 | Keputusan entry dalam 07.00–23.00 WIB |
| E1 | Keputusan entry dalam 07.00–13.00 WIB saja |

## 5. Kontrol acak

Untuk tiap versi, tiap hari: ambil koin acak sebanyak jumlah kandidat versi itu di hari tersebut.
- ARM 1: jumlah anggota K yang punya data. ARM 2: jumlah kandidat short.
- Kolam pengambilan: koin layak (umur dan data) yang bukan kandidat hari itu, tanpa pengembalian.
- Aturan A/B/C/D/E-nya sama persis.
- 5 seed (1–5). Seed numpy = seed × 1000 + indeks K.
- Exp kontrol = rata-rata R dari semua trade 5 seed digabung.

## 6. Alur seleksi (per arm, terpisah)

1. **Discovery:** 216 versi dihitung. Versi dibuang kalau **n < 40 atau exp ≤ 0**. Sisanya lanjut ke Validation.
2. **Validation (sekali):** versi yang lolos dihitung, baseline ikut dihitung sebagai pembanding.
   - **Finalis = 5 versi teratas berdasarkan exp Validation.** Semuanya otomatis sudah exp > 0 di Discovery.
   - **[tambahan]** Hanya versi dengan n Validation ≥ 15 yang boleh diranking. Tie-break: exp Discovery.
   - Alasan tambahan: Validation hanya 43 hari, jadi versi dengan 3 trade bisa menang ranking karena kebetulan. Kalau kurang dari 5 versi memenuhi syarat, finalis = yang memenuhi saja (bisa 0).
3. **Holdout (sekali):** 5 finalis + baseline + kontrol masing-masing.
4. **Holdout-Bersih [tambahan] (sekali, terakhir):** finalis yang sama + baseline + kontrol, ambang sama.

## 7. Kriteria PASS (semua harus terpenuhi; dari Nanda, tidak diubah)

| Cek | Ambang |
|---|---|
| Jumlah trade | n ≥ 60 |
| Expectancy setelah fee | exp ≥ +0.15R |
| Profit factor | PF ≥ 1.3 |
| Mengalahkan kontrol | exp − exp kontrol ≥ +0.20R per trade |
| Drawdown | max DD ≤ 25R. Kurva R kumulatif diurut waktu entry. |
| Konsentrasi | Bulan terbaik ≤ 40% dari total R. Bulan = bulan T0. Total ≤ 0 otomatis gagal. |

### Label akhir per finalis

| Label | Arti |
|---|---|
| **LOLOS** | PASS di Holdout dan PASS di Holdout-Bersih. |
| **LOLOS-TERCEMAR (belum terkonfirmasi)** | PASS di Holdout saja. |
| **TIDAK KONSISTEN** | PASS di Holdout-Bersih saja. |
| **GAGAL** | Tidak PASS di keduanya. |

Hanya label LOLOS yang boleh dipertimbangkan untuk paper trading forward. Itu tetap bukan uang sungguhan sebelum ada data forward.

## 8. Laporan
Tiap arm dilaporkan terpisah. Isinya:
- Tabel 216 versi Discovery.
- Efek per faktor: rata-rata selisih exp level x vs level 0, pada versi yang faktor lainnya sama.
- Tabel Validation dan daftar finalis.
- Finalis vs baseline vs kontrol di Holdout dan Holdout-Bersih.
- Hash commit tiap tahap.

Normal-trade long = Batch 2 (bukan bagian dokumen ini).

## 9. Risiko yang sudah diketahui (dicatat sebelum hasil)

- **Multiple testing:** 216 versi per arm. Walaupun tidak ada edge sama sekali, sebagian versi tetap bisa exp > 0 di Discovery karena kebetulan, dan versi terbaiknya pasti terlihat bagus. Penyaring sebenarnya adalah Validation, Holdout, dan Holdout-Bersih.
- **Riwayat ARM 1 (long):**
  - Long squeeze v5 GAGAL (exp −0.196).
  - Dual Squeeze v8 GAGAL (exp −0.370).
  - Riset sebelumnya belum menemukan edge long top gainer setelah fee.
- **Riwayat ARM 2 (short):**
  - Basisnya dibangun di periode Holdout ini.
  - Modul yang sama GAGAL di blok v4 (yang berisi Validation): v4, v6, v7, termasuk −100.6R di Feb 1–12.
- **K1 dan C2 sempit:** n bisa kecil. Versi dengan n < 40 otomatis gugur di Discovery.
- **B1 hampir tidak pernah aktif.** Diukur di data Discovery (ETH, Desember 2025):
  - Jarak entry ke SL B0 median 3.9–4.3 ATR (long) dan 4.4–5.2 ATR (short).
  - Kasus dengan jarak < 1.5 ATR hanya 0–4%.
  - Akibatnya versi B1 hampir identik dengan B0. Sekitar sepertiga sampai setengah grid adalah duplikat praktis. Ini tidak diubah karena bagian dari spesifikasi.

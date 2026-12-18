# Pra-registrasi v5: modul LONG dengan tanda akumulasi (A1–A8)
Dikunci 2026-12-13, SEBELUM simulasi. Dasar: skill §15 (bacaan 7 chart Nanda, dikonfirmasi Nanda 13 Des 2026) +
koreksi Nanda 10 Des (§14). Skrip: `v5_long.py`. Ambang di bawah tidak boleh diubah setelah melihat hasil.

## Aturan entry LONG (bar 5m, close bar i)
Dasar yang sama dengan v3: entry setelah bar kandidat tutup (t0h=1), jendela sampai T+17 jam, crypto saja,
fee 0.06%/sisi + slip 0.05%, SL awal min(low 12 bar, EMA200) −0.2%, jarak SL 0.3–8%.
| Kode | Syarat | Angka (dikunci) |
|---|---|---|
| Gerbang | BTC 4H close > EMA200 4H | bar 4H terakhir yang sudah selesai |
| Squeeze | EMA21 > EMA200, (EMA21−EMA200)/harga ≤ 1.5%, persentil lebar BB bar sebelumnya ≤ 40 (144 bar) | sama dengan v3 |
| A1 | Harga memotong EMA21 ≥ 3 kali dalam 24 bar sebelum i | tanda (close − EMA21) berganti ≥ 3 kali |
| A2 | Volume kering: rata-rata 5 bar / rata-rata 20 bar, dihitung di bar i−1 | ≤ 0.70 |
| A3 | Sapuan EMA200: low terendah 12 bar terakhir ≤ EMA200 × 1.003, dan EMA21 > EMA200 di semua 12 bar itu | — |
| A4 | Kemiringan EMA200 5m naik | EMA200[i] > EMA200[i−50] |
| A5 | TF besar searah | EMA21 1H > EMA200 1H (bar 1H terakhir yang selesai) |
| A6 | Likuiditas | perputaran 24 jam (USDT, dari bar 1H) ≥ 5 juta |
| A8 | Bukan sisa sumbu raksasa | high tertinggi 48 jam terakhir ≤ 1.25 × close bar i |
| Pemicu T1 | candle hijau, close > EMA21, badan 0.2–1.0 × ATR14, volume ≥ 2 × rata-rata 20 bar sebelumnya | sama dengan v3 |
A7 (jam) TIDAK dipakai sebagai filter; hanya dilaporkan per jendela WIB (06–09, 13–14, 17–19.30, 21–23, lainnya).

## Exit
Utama: X1 (SL+ aktif +1.5R, pivot 3, maks 72 jam, tanpa TP). Sekunder: varian pilihan v4 bila v4 sudah memilih satu.

## Kandidat
Utama: daftar versi koreksi B2 (24h% ≥ −3% + konteks 1D/7D) bila Tahap 2 sudah membangunnya.
Bila belum ada: daftar lama (bar 1H 06:00 WIB naik ≥ 2%), dilabeli "kandidat lama" di laporan.

## Periode & vonis
- Periode `disc` (Sep–Des 2026) DIKECUALIKAN: chart contoh Nanda berasal dari periode ini.
- Vonis utama: blok `v4` (±29 Nov 2025 – 12 Feb 2026, belum disentuh), dijalankan SEKALI.
- Sekunder (dilabeli "sudah pernah dipakai untuk riset long"): v3 + oos + fresh digabung.
- Ambang lolos (semua wajib): n ≥ 60 · exp > +0.10R · PF ≥ 1.2 · maxDD ≤ 20R · total tanpa top-3 > 0 ·
  exp > kontrol acak (aturan & gerbang sama) · rata-rata menang ≥ 2.0R.
  n 30–59 dengan cek lain lolos = INDIKATIF (boleh paper/demo, bukan uang). n < 30 = belum cukup data.
- Deskriptif (tidak menentukan vonis): ablasi satu-per-satu (tiap A dilepas), dan hasil per jendela jam (A7).

## Catatan kejujuran
- Ciri A1–A8 diambil dari 7 gambar 2 token yang dipilih Nanda (bias seleksi). Uji ini yang memutuskan, bukan gambarnya.
- Long hanya aktif saat BTC 4H bull; blok v4 bisa didominasi bear → n kecil. Dicatat sekarang.
- Ambang A2 0.70, A6 5 juta, A8 1.25 ditetapkan sebelum melihat data dan tidak dioptimasi.

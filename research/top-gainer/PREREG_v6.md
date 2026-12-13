# Pra-registrasi v6: kandidat di 3 jendela WIB (modul SHORT-bear)
Dikunci 2026-12-13, SEBELUM simulasi. Permintaan Nanda (10 Des 2026): "cari kandidat di jam 6-9 pagi, 1-2 siang,
dan jam 5-7.30 sore" (top gainer baru sering muncul di luar pagi). Skrip: `v6_windows.py`.
Ambang di bawah tidak boleh diubah setelah melihat hasil.

## Basis (tidak berubah dari v3/live)
Pemicu T1 + S0, exit X1 (SL+ +1.5R, pivot 3, maks 72 jam), gerbang BTC 4H < EMA200 saat entry, crypto saja (D28),
umur ≥ 35 hari, RSI 4H > 20 (bar 4H terakhir yang selesai sebelum bar kandidat), fee 0.06%/sisi + slip 0.05%.
Data 5m tiap kandidat dimulai 34 jam sebelum bar kandidat (sama dengan backtest lama dan engine live).

## Definisi kandidat per jam
Bar kandidat = bar 1H yang turun ≥ 2% dari open: (open − low)/open ≥ 0.02 — sama persis dengan aturan 06:00 sekarang.
Entry hanya untuk candle 5m yang close-nya SETELAH bar kandidat tutup, sampai 16 jam sesudahnya.

| Kode | Jendela WIB | Bar kandidat (WIB, jam buka) |
|---|---|---|
| W0 | basis = live sekarang | 06:00 |
| F1 | 06:00–09:00 | 06:00, 07:00, 08:00 |
| F2 | 13:00–14:00 | 13:00 |
| F3 | 17:00–19:30 | 17:00, 18:00, dan setengah bar 19:00–19:30 (dari 6 bar 5m; diputuskan 19:30) |
| ALL | F1 + F2 + F3 | semua di atas |

**Satu simbol satu urusan (realistis untuk live):** kandidat baru untuk simbol yang sama DIABAIKAN selama simbol itu
masih punya kandidat aktif (jendela 16 jam belum habis dan belum entry) atau posisi terbuka. Kandidat diproses urut waktu.
Entry yang jatuh saat BTC bull menghabiskan kandidat itu (tidak ada posisi), sama dengan v3.

## Data
- Periode deskriptif (sudah pernah dipakai): v3, oos, fresh, disc. Tidak ada parameter yang dipilih dari sini.
- Periode vonis: blok `v4` (±29 Nov 2025 – 12 Feb 2026, belum disentuh untuk modul short), dijalankan SEKALI.
- Hanya kandidat yang jendela entry-nya bersinggungan dengan masa BTC bear yang diunduh 5m-nya (kandidat lain pasti
  tidak menghasilkan trade short karena gerbang BTC). Ini menghemat unduhan, bukan filter hasil.

## Vonis (blok v4, semua wajib untuk "TAMBAH JENDELA DI LIVE")
1. ALL: n ≥ 60 · exp > +0.10R · PF ≥ 1.2 · maxDD ≤ 20R · total tanpa top-3 > 0 · exp > kontrol acak
   (kontrol = koin acak non-kandidat di jam yang sama, jumlah sama, aturan & gerbang sama).
2. Trade TAMBAHAN (ALL dikurangi trade yang juga ada di W0): exp > +0.10R dan PF ≥ 1.2, n ≥ 30.
3. R per hari ALL > R per hari W0.
n ALL 30–59 dengan semua cek lain lolos = INDIKATIF (boleh paper, bukan uang). n < 30 = belum cukup data.
Per jendela (F1, F2, F3) dan per jam = deskriptif, tidak menentukan vonis (menghindari memilih jendela terbaik dari data).

## Catatan kejujuran
- Blok v4 juga dipakai untuk vonis v4 (exit) dan v5 (long). Tiga hipotesis berbeda, masing-masing sekali.
- Universe = kontrak yang masih listing hari ini (bias survivor), sama seperti v0–v5.
- Modul long tidak diuji di sini; v5 melaporkan hasil long per jendela WIB yang sama (A7).

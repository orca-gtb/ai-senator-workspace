# Adendum PREREG_v5: definisi kandidat B2 (Tahap 2)
Dikunci 2026-12-13, SEBELUM v5 dijalankan dan sebelum melihat hasil apa pun dengan daftar ini.
Dasar: koreksi Nanda 10 Des (skill §14): "daftar pasar diurut 24h% dari tertinggi sampai ±−3% ... cek konteks 1D & 7D ...
nilai respon harga ke EMA & BB, bukan % koreksi". Skrip: `b2_cands.py`.

## Definisi (dihitung pada 07:00 WIB = 00:00 UTC, dari bar 1H yang sudah selesai)
- T = bar 1H 06:00 WIB (23:00 UTC), sama dengan semua uji sebelumnya. Snapshot = close bar T (pukul 07:00 WIB).
- 24h% = close(T) / close(T − 24 jam) − 1.  **Kandidat B2 = koin crypto dengan 24h% ≥ −3%**, umur ≥ 35 hari, data 1H ≥ 900 bar.
- Tidak ada filter lain di daftar: seleksi dilakukan oleh aturan entry v5 (squeeze + A1–A8 + pemicu T1), sesuai
  "nilai respon harga ke EMA & BB".
- Konteks 1D & 7D TIDAK dipakai sebagai filter (Nanda belum memberi angka). Dilaporkan deskriptif:
  7D% = close(T)/close(T − 168 jam) − 1, kelompok: "turun dalam" (≤ −15%), "netral" (−15%..+15%), "habis rally" (≥ +15%).
  Kelompok 24h%: −3..0%, 0..+5%, +5..+15%, ≥ +15%.

## Kontrol acak (untuk cek "exp > kontrol" di v5)
Per hari: sampel acak (seed 7) dari SEMUA koin crypto yang memenuhi syarat umur/data (tanpa syarat 24h%), jumlah = jumlah
kandidat B2 hari itu. Aturan entry & gerbang sama. Kontrol ini menjawab: apakah daftar B2 lebih baik dari koin acak.

## Data
5m kontinu per simbol (`m5store.py`), jendela tiap kandidat [T − 34 jam, T + 90 jam) = sama persis dengan berkas per
kandidat lama. Perbedaan teknis tunggal: syarat lama "data 15m ≥ 300 bar" (tidak dipakai oleh aturan long) diganti
"data 5m ≥ 500 bar". Tidak ada aturan entry/exit/ambang yang berubah.

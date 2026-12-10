# Pra-registrasi backtest: Orca Squeeze Combo v1
Dikunci 2026-12-10, SEBELUM v1 dijalankan. Dasar: koreksi Nanda 10 Des (duo combo EMA + BB 21/1.5, entry saat pola selesai, dua arah)
dan audit 16 trade nyata (entry saat EMA rapat menang, saat EMA lebar = mengejar = kalah).

## Data & periode
- Bitget USDT-M perpetual, API publik. Simbol = daftar kontrak saat ini (bias survivorship: koin yang sudah delisting tidak ada → dicatat).
- **Discovery (kalibrasi)** = 75 hari periode v0 (±24 Sep – 8 Des 2026). Boleh dipakai memilih ambang.
- **Uji segar (penentu LOLOS/GAGAL)** = 75 hari SEBELUMNYA (±11 Jul – 23 Sep 2026). Belum pernah dilihat. Dijalankan SEKALI dengan ambang terpilih.

## Kandidat (as-of, sama dengan v0 + cermin)
- Jendela 06:00 WIB (bar 1H 23:00 UTC).
- Long: (high−open)/open ≥ 2%. Short: (open−low)/open ≥ 2%. Koin yang dua-duanya → masuk dua daftar.
- Riwayat ≥ 35 hari. RSI 4H ≥ 80 → long dilewati; RSI 4H ≤ 20 → short dilewati.
- Kontrol: koin acak hari yang sama yang TIDAK bergerak ≥2% ke arah mana pun, jumlah = jumlah kandidat long hari itu. Aturan entry/exit identik, dijalankan long dan short.

## Entry 5m (dicari dari 06:00 sampai 23:00 WIB hari itu; data 5m mulai T−34 jam supaya EMA200 matang)
Long (short = cermin):
1. EMA21 > EMA200 (5m).
2. **Squeeze EMA**: (EMA21 − EMA200) / close ≤ G.
3. **Squeeze BB**: lebar BB(21, 1.5) bar SEBELUM pemicu ada di persentil ≤ P dari 144 bar terakhir (12 jam).
4. **Koreksi**: dalam 6 bar sebelum pemicu ada low ≤ EMA21.
5. **Pemicu**: candle hijau, close > BB atas, volume ≥ V × rata-rata 20 bar sebelumnya.
6. Opsional (parameter A): EMA21 cross EMA200 terjadi ≤ 72 bar (6 jam) sebelumnya.
7. Opsional (parameter R): RSI 15m dan RSI 1H (bar selesai) di 50–70 (short: 30–50).
- Entry di close bar pemicu, satu trade per kandidat per arah.

## Risiko, SL, exit (sama dengan v0 — v0 exit terbukti paling baik dari varian yang dicoba)
- SL awal = min(low 12 bar terakhir, EMA200) × 0.998 (short: max(high 12 bar, EMA200) × 1.002). Jarak wajib 0.3%–8%.
- Risiko 1R; ukuran N = 1/(jarak + 0.12%). Fee 0.06%/sisi + slippage 0.05%/sisi.
- Trailing mulai ≥ 1.5R: SL+ = max(SL, entry + biaya, low 12 bar). Exit lelah: EMA21 15m cross EMA200 15m berlawanan. Batas 72 jam.

## Grid kalibrasi (dipilih di discovery saja)
G ∈ {0.5%, 1.0%, 1.5%} × P ∈ {20, 40} × V ∈ {1.5, 2.5} × A ∈ {bebas, ≤6 jam} × R ∈ {mati, hidup} = 48 kombinasi per arah.
Pemilihan: expectancy tertinggi dengan n ≥ 60 di discovery, per arah. Satu kombinasi per arah dibawa ke uji segar.

## Ambang LOLOS (di periode uji segar, per arah)
| Metrik | Ambang |
|---|---|
| n | ≥ 60 (kurang = "belum cukup data") |
| Expectancy setelah biaya | > +0.10R |
| Profit factor | ≥ 1.2 |
| Max drawdown | ≤ 20R |
| Tanpa 3 trade terbaik | total > 0 |
| Lawan kontrol (aturan sama, koin acak) | expectancy metode > kontrol |

Catatan: ambang v1 sedikit lebih longgar dari v0 (0.10R vs 0.15R, PF 1.2 vs 1.3) karena n per arah lebih kecil; dicatat terbuka di sini,
bukan diubah sesudah melihat hasil. Karena 48 kombinasi dipilih di discovery, hasil discovery PASTI terlihat bagus (overfitting) —
yang dihitung hanya uji segar.

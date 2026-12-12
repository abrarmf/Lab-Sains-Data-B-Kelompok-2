# Evaluasi ulang model prediktif

Dibuat otomatis oleh `python model/evaluasi_ulang.py` setiap pembaruan data. Jangan diedit tangan.
Penanggung jawab: Abrar Mohammad Fathur · direview: Abrar, Dezra, Samuel

## Cara kerja
- Setiap tahun target 2017–2026, kelima model menebak P0 35 kab/kota hanya dengan data sampai tahun sebelumnya (regresi dilatih ulang tiap tahun). MAE = rata-rata selisih absolut dengan angka BPS (poin persen).
- Model aktif dipantau mulai tahun target 2023, berawal dari pilihan TK3: **Naif (nilai terakhir)**.
- **Aturan tindak lanjut** (ditulis 12 Des 2026): bila satu model lain lebih baik dari model aktif pada dua tahun target terakhir berturut-turut, model dipilih ulang dengan MAE terkecil atas semua tahun target 2017 sampai tahun itu, lalu dipakai mulai tahun target berikutnya.
- Aturan ditulis sesudah hasil 2023–2026 terlihat. Penerapan mundur di bawah ini menunjukkan apa yang akan terjadi bila aturan sudah berlaku sejak 2023; bukti yang benar-benar baru datang dari data 2027 (rilis BPS sekitar Oktober 2027).

## Hasil per tahun target

| Tahun target | Model aktif | MAE model aktif | MAE naif | Model aktif vs naif | Terbaik tahun itu | Tindakan |
|---|---|---|---|---|---|---|
| 2023 | Naif (nilai terakhir) | 0,185 | 0,185 | sama dengan naif | Naif (nilai terakhir) (0,185) | – |
| 2024 | Naif (nilai terakhir) | 0,268 | 0,268 | sama dengan naif | Regresi linear (gabungan) (0,181) | – |
| 2025 | Naif (nilai terakhir) | 0,941 | 0,941 | sama dengan naif | Regresi linear (gabungan) (0,626) | Drift 5 tahun, Drift teredam 3 tahun, Tren log-linear 8 tahun, Regresi linear (gabungan) lebih baik dari model aktif dua tahun berturut-turut (2024 dan 2025) → pilih ulang dengan MAE 2017–2025: Regresi linear (gabungan) 0,597 vs Naif (nilai terakhir) 0,607. Dipakai mulai tahun target 2026. |
| 2026 | Regresi linear (gabungan) | 0,152 | 0,241 | lebih baik | Drift teredam 3 tahun (0,144) | – |

## MAE semua model per tahun target (2017–2026)

| Tahun | Naif (nilai terakhir) | Drift 5 tahun | Drift teredam 3 tahun | Tren log-linear 8 tahun | Regresi linear (gabungan) |
|---|---|---|---|---|---|
| 2017 | 0,237 | 0,339 | 0,102 | 0,452 | 0,146 |
| 2018 | 1,591 | 1,221 | 1,500 | 0,982 | 1,271 |
| 2019 | 0,471 | 0,164 | 0,169 | 0,572 | 0,387 |
| 2020 | 0,584 | 1,107 | 0,967 | 0,680 | 1,059 |
| 2021 | 0,379 | 0,782 | 0,625 | 1,216 | 0,963 |
| 2022 | 0,811 | 0,544 | 0,893 | 0,271 | 0,312 |
| 2023 | 0,185 | 0,274 | 0,212 | 0,321 | 0,424 |
| 2024 | 0,268 | 0,204 | 0,184 | 0,211 | 0,181 |
| 2025 | 0,941 | 0,884 | 0,733 | 0,806 | 0,626 |
| 2026 | 0,241 | 0,201 | 0,144 | 0,686 | 0,152 |
| **rata-rata** | **0,571** | **0,572** | **0,553** | **0,620** | **0,552** |

## Model aktif sekarang: Regresi linear (gabungan)
Perkiraan P0 Jawa Tengah 2027: **9,11%** (rentang 80%: 8,33–10,12; dari persentil 10/90 galat model aktif 2017–2026: -1,007 / 0,782 poin). Angka 2026: 9,21%. Perkiraan semua wilayah ada di tabel `prediksi` dan di dasbor.

## Yang dilakukan bila model melemah
- Setiap rilis BPS baru, baris tahun target baru muncul di tabel ini dan di dasbor (halaman Prediktif).
- Bila model aktif kalah dari naif pada tahun terbaru, memo keputusan menyebutnya dan menyarankan perencana memakai angka tahun terakhir (naif) sebagai pegangan untuk tahun itu.
- Hasil TK3 (pemilihan dari data latih 2017–2022, nilai uji 2023–2026) tetap di `model/hasil-evaluasi.md` dan tidak diubah.

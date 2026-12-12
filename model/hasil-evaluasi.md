# Hasil evaluasi model prediktif

Dibuat otomatis oleh `python model/prediksi.py` dari `lentera.duckdb`. Jangan diedit tangan.
Penanggung jawab: Abrar Mohammad Fathur · dicek ulang: Samuel · direview: Abrar, Dezra, Samuel

## Yang diprediksi dan cara mengujinya
- **Target:** P0 (% penduduk miskin) tiap kabupaten/kota pada Maret tahun berikutnya, satuan poin persen.
- **Data latih:** tahun target **2017–2022** (35 × 6 = 210 tebakan). Dipakai melatih regresi dan **memilih** model (aturan ditetapkan sebelum melihat data uji: MAE latih terkecil).
- **Data uji:** tahun target **2023–2026** (35 × 4 = 140 tebakan; 4 dari 17 tahun ≈ 24%). Tidak dipakai untuk memilih model.
- Pemisahan **menurut waktu**, tidak diacak. Tebakan untuk tahun *t* hanya memakai data sampai *t*−1. Regresi di bagian latih memakai koefisien yang dilatih sampai *t*−1; di bagian uji memakai koefisien dari data latih saja.
- **Pembanding (baseline):** naif = P0 tahun ini dipakai untuk tahun depan.
- **Metrik:** MAE = rata-rata selisih absolut prediksi dengan angka BPS, dalam poin persen.

## MAE semua model

| Model | MAE latih 2017–2022 | MAE uji 2023–2026 | Beda MAE vs naif di uji (negatif = lebih baik) | Lebih baik dari naif di uji (wilayah) |
|---|---|---|---|---|
| Naif (nilai terakhir) ★ dipakai | 0,679 | 0,409 | – | – |
| Drift 5 tahun | 0,693 | 0,390 | -4,5% | 23 dari 35 |
| Drift teredam 3 tahun | 0,709 | 0,318 | -22,1% | 33 dari 35 |
| Tren log-linear 8 tahun | 0,696 | 0,506 | 23,8% | 6 dari 35 |
| Regresi linear (gabungan) | 0,690 | 0,342 | -16,4% | 26 dari 35 |

## Kesimpulan

- **Aturan pemilihan memilih pembanding naif.** Pada data latih 2017–2022 tidak ada model yang lebih baik daripada naif (naif 0,679; model lain 0,693, 0,709, 0,696, 0,690). Masa latih memuat penurunan serentak 2018 dan pandemi 2020–2021, saat tren lama tidak berlaku.
- **Di data uji 2023–2026 hasilnya berbalik:** Drift teredam 3 tahun (MAE 0,318) dan model lain yang mengikuti tren lebih baik daripada naif (0,409). Masa uji lebih tenang, sehingga tren lama kembali berguna.
- **Model tidak diganti setelah melihat data uji**, karena itu sama dengan membocorkan soal ujian: angka uji akan terlalu optimistis. Pada TK3 perkiraan resmi 2027 = naif (P0 2026); drift teredam hanya **skenario tren**. Sejak Tugas Besar, model aktif ditentukan aturan evaluasi ulang tiap pembaruan (`model/evaluasi-ulang.md`).
- Artinya bagi perencana: untuk tahun depan, angka tahun ini adalah tebakan yang sulit dikalahkan. Lapis prediktif berguna sebagai rentang ketidakpastian dan pengingat arah, bukan angka pasti.

## MAE per jenis wilayah (data uji)

| Jenis | Naif (nilai terakhir) | Drift 5 tahun | Drift teredam 3 tahun | Tren log-linear 8 tahun | Regresi linear (gabungan) |
|---|---|---|---|---|---|
| kabupaten | 0,437 | 0,432 | 0,343 | 0,550 | 0,370 |
| kota | 0,274 | 0,191 | 0,201 | 0,295 | 0,207 |

## MAE per tahun uji

| Tahun | Naif (nilai terakhir) | Drift 5 tahun | Drift teredam 3 tahun | Tren log-linear 8 tahun | Regresi linear (gabungan) |
|---|---|---|---|---|---|
| 2023 | 0,185 | 0,274 | 0,212 | 0,321 | 0,424 |
| 2024 | 0,268 | 0,204 | 0,184 | 0,211 | 0,179 |
| 2025 | 0,941 | 0,884 | 0,733 | 0,806 | 0,601 |
| 2026 | 0,241 | 0,201 | 0,144 | 0,686 | 0,163 |

## Rentang 80%
Diambil dari persentil 10 dan 90 galat model terpilih pada data **latih** (q10 = -0,610, q90 = 1,384 poin). Pada data **uji**, 95,7% angka sebenarnya jatuh di dalam rentang ini (target 80%): rentangnya agak lebar karena masa latih penuh guncangan.

## Koefisien regresi (dilatih dengan tahun target 2013–2022)
Δp0 = 0,162 + (0,031)·Δp0(t−1) + (-0,315)·Δp0(t−2) + (-0,0546)·p0(t−1)

## Perkiraan provinsi 2027 dengan model pilihan TK3 (perkiraan resmi sekarang: `model/evaluasi-ulang.md`)
P0 Jawa Tengah 2027: **9,21%** (rentang 80%: 7,83–9,82). Skenario tren (drift teredam): 8,95%. Perkiraan semua wilayah ada di tabel `prediksi` di database dan di dasbor.

## Rincian per wilayah (MAE data uji, poin)

| Wilayah | Jenis | Naif (nilai terakhir) | Drift 5 tahun | Drift teredam 3 tahun | Tren log-linear 8 tahun | Regresi linear (gabungan) |
|---|---|---|---|---|---|---|
| Kabupaten Kebumen | kabupaten | 0,800 | 0,828 | 0,575 | 0,889 | 0,660 |
| Kabupaten Wonosobo | kabupaten | 0,762 | 0,648 | 0,578 | 0,653 | 0,524 |
| Kabupaten Purbalingga | kabupaten | 0,713 | 0,776 | 0,665 | 0,793 | 0,562 |
| Kabupaten Banyumas | kabupaten | 0,565 | 0,438 | 0,406 | 0,637 | 0,340 |
| Kabupaten Banjarnegara | kabupaten | 0,540 | 0,458 | 0,424 | 0,671 | 0,479 |
| Kabupaten Brebes | kabupaten | 0,540 | 0,522 | 0,368 | 0,571 | 0,471 |
| Kabupaten Pemalang | kabupaten | 0,515 | 0,561 | 0,360 | 0,638 | 0,534 |
| Kabupaten Temanggung | kabupaten | 0,488 | 0,400 | 0,328 | 0,521 | 0,439 |
| Kabupaten Pekalongan | kabupaten | 0,468 | 0,539 | 0,323 | 0,533 | 0,469 |
| Kabupaten Klaten | kabupaten | 0,460 | 0,385 | 0,321 | 0,542 | 0,363 |
| Kabupaten Purworejo | kabupaten | 0,458 | 0,339 | 0,317 | 0,476 | 0,320 |
| Kabupaten Rembang | kabupaten | 0,455 | 0,380 | 0,331 | 0,421 | 0,319 |
| Kabupaten Tegal | kabupaten | 0,448 | 0,348 | 0,396 | 0,359 | 0,311 |
| Kabupaten Cilacap | kabupaten | 0,445 | 0,578 | 0,378 | 0,758 | 0,386 |
| Kabupaten Sragen | kabupaten | 0,432 | 0,523 | 0,425 | 0,613 | 0,464 |
| Kabupaten Demak | kabupaten | 0,420 | 0,338 | 0,314 | 0,588 | 0,317 |
| Kota Magelang | kota | 0,403 | 0,269 | 0,273 | 0,326 | 0,339 |
| Kabupaten Magelang | kabupaten | 0,388 | 0,315 | 0,297 | 0,532 | 0,284 |
| Kota Surakarta | kota | 0,383 | 0,174 | 0,270 | 0,330 | 0,163 |
| Kabupaten Wonogiri | kabupaten | 0,368 | 0,499 | 0,390 | 0,715 | 0,403 |
| Kabupaten Grobogan | kabupaten | 0,360 | 0,303 | 0,227 | 0,376 | 0,265 |
| Kabupaten Blora | kabupaten | 0,357 | 0,335 | 0,271 | 0,512 | 0,291 |
| Kabupaten Kendal | kabupaten | 0,352 | 0,308 | 0,278 | 0,496 | 0,272 |
| Kabupaten Karanganyar | kabupaten | 0,350 | 0,507 | 0,339 | 0,589 | 0,389 |
| Kabupaten Pati | kabupaten | 0,333 | 0,353 | 0,207 | 0,459 | 0,273 |
| Kabupaten Batang | kabupaten | 0,325 | 0,428 | 0,297 | 0,615 | 0,327 |
| Kabupaten Jepara | kabupaten | 0,312 | 0,192 | 0,208 | 0,294 | 0,224 |
| Kabupaten Boyolali | kabupaten | 0,292 | 0,431 | 0,264 | 0,529 | 0,341 |
| Kabupaten Semarang | kabupaten | 0,278 | 0,233 | 0,208 | 0,374 | 0,218 |
| Kota Pekalongan | kota | 0,250 | 0,216 | 0,181 | 0,335 | 0,173 |
| Kabupaten Kudus | kabupaten | 0,250 | 0,245 | 0,229 | 0,375 | 0,208 |
| Kota Semarang | kota | 0,235 | 0,224 | 0,201 | 0,321 | 0,258 |
| Kabupaten Sukoharjo | kabupaten | 0,195 | 0,304 | 0,211 | 0,417 | 0,266 |
| Kota Tegal | kota | 0,195 | 0,161 | 0,162 | 0,234 | 0,141 |
| Kota Salatiga | kota | 0,177 | 0,105 | 0,119 | 0,222 | 0,165 |

## Keterbatasan
- Hanya 17 titik per wilayah; model tidak tahu kebijakan baru atau guncangan (pandemi 2020–2021, penurunan serentak 2018).
- P0 kab/kota berasal dari survei sampel; selisih di bawah ±0,5 poin bisa masih dalam galat sampel.
- Cek ulang manual satu angka MAE: lihat `LOG-AI.md`.

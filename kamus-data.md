# Kamus data

Penanggung jawab: Samuel Pinondang Simanjuntak · 6 Des 2026 · direview: Abrar, Dezra, Samuel. Semua berkas CSV memakai koma sebagai pemisah dan **titik** sebagai desimal (di situs BPS, desimal memakai koma).

## `data/bersih/kemiskinan_kabkota_2010_2026.csv` (612 baris)
Sumber: BPS Jateng, *Kemiskinan Menurut Kabupaten/Kota di Provinsi Jawa Tengah*. Contoh sampel: `data/sampel/kemiskinan_2026.csv` (36 baris tahun 2026).

| Kolom | Tipe | Arti | Contoh |
|---|---|---|---|
| `tahun` | bilangan bulat | Tahun data (kondisi Maret) | `2026` |
| `kode` | teks 4 digit | Kode wilayah BPS. `3300` = provinsi, `33xx` = kabupaten, `337x` = kota | `3329` |
| `wilayah` | teks | Nama wilayah sesuai tabel BPS | `Kabupaten Brebes` |
| `garis_kemiskinan` | desimal | Garis kemiskinan, rupiah per kapita per bulan | `630870.00` |
| `jumlah_miskin_ribu` | desimal | Jumlah penduduk miskin, ribu jiwa | `252.88` |
| `p0` | desimal | Persentase penduduk miskin (P0), % | `13.89` |

## `data/bersih/tpt_kabkota.csv` (540 baris)
Sumber: BPS Jateng, *Tingkat Pengangguran Terbuka (TPT) Menurut Kabupaten/Kota*. Tahun 2016 tidak ada di tabel sumber.

| Kolom | Tipe | Arti | Contoh |
|---|---|---|---|
| `tahun` | bilangan bulat | Tahun (Sakernas Agustus) | `2025` |
| `kode` | teks | Kode wilayah BPS | `3329` |
| `tpt` | desimal | Tingkat pengangguran terbuka, % angkatan kerja | `8.07` |

## `data/bersih/rls_kabkota.csv` (252 baris)
Sumber: BPS Jateng, *[IPM] Rata-rata Lama Sekolah Menurut Kabupaten/Kota*. Tabel sumber hanya menyediakan 2020–2026.

| Kolom | Tipe | Arti | Contoh |
|---|---|---|---|
| `tahun` | bilangan bulat | Tahun | `2026` |
| `kode` | teks | Kode wilayah BPS | `3329` |
| `rls` | desimal | Rata-rata lama sekolah penduduk usia ≥ 25 tahun, tahun | `6.62` |

## `data/peta/jateng_kabkota.geojson` (35 fitur)
| Properti | Arti |
|---|---|
| `kode` | Kode wilayah BPS (dipakai untuk menggabungkan dengan CSV) |
| `wilayah` | Nama wilayah versi BPS |
| `nama_gadm`, `hasc` | Nama dan kode asli di GADM |

## Database `lentera.duckdb` (TK2)
Dibangun oleh `etl/muat.py`; skema di `skema/skema.sql` dan `skema/erd.md`.

| Tabel | Baris | Kunci | Isi |
|---|---|---|---|
| `wilayah` | 36 | `kode` | `kode`, `nama`, `jenis` (`provinsi`/`kabupaten`/`kota`, dari awalan nama) |
| `tahun` | 17 | `tahun` | `pandemi` (2020–2021), `ada_tpt`, `ada_rls` (tabel BPS tersedia atau tidak) |
| `kemiskinan` | 612 | `(tahun, kode)` | kolom sama dengan CSV kemiskinan, tanpa `wilayah` |
| `tpt` | 540 | `(tahun, kode)` | `tpt` |
| `rls` | 252 | `(tahun, kode)` | `rls` |
| `stg_*` | 612/540/252 | – | salinan CSV apa adanya (semua teks), untuk pemeriksaan mutu |
| `v_kabkota` (view) | 595 | – | `kemiskinan` + `nama`, `jenis`, tanpa baris provinsi |
| `model_galat` | 1.750 | – | dari `model/prediksi.py`: `kode`, `tahun` (target), `bagian` (`latih`/`uji`), `model`, `prediksi`, `aktual`, `galat` (= prediksi − aktual, poin) |
| `model_ringkas` | 5 | `model` | `mae_latih`, `mae_uji`, `label`, `terpilih` |
| `model_per_wilayah` | 35 | `kode` | MAE data uji tiap model per wilayah (`mae_naif`, `mae_drift5`, `mae_redam`, `mae_loglin`, `mae_regresi`) |
| `model_meta` | 1 | – | model terpilih, batas latih/uji, q10/q90 galat latih, cakupan rentang di data uji, koefisien regresi |
| `prediksi` | 36 | `kode` | `p0_pred` (resmi), `lo`/`hi` (rentang 80%), `naif`, `skenario_tren` (drift teredam) untuk tahun berikutnya |
| `saran_prioritas` | 35 | `kode` | dari `preskriptif/prioritas.py`: enam indikator, `skor`, `label` (arah program), `pangsa_pagu_persen`, `peringkat`, `didahulukan` |
| `uji_preskriptif` | 8 | – | tahun asal 2022–2025 × 2 aturan: `cakupan_penduduk_miskin_persen`, `tertangkap_10_p0_tertinggi` |

## `dasbor/data.json`
Keluaran `analisis/bangun_data.py`, seluruhnya dari query ke `lentera.duckdb`: seri per wilayah, ringkasan deskriptif, korelasi dan regresi (diagnostik), hasil backtest dan perkiraan (prediktif), serta bahan indeks prioritas (preskriptif). Jangan diedit tangan.

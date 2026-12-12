# Laporan mutu data

Penanggung jawab: Samuel Pinondang Simanjuntak · 12 Des 2026 · direview: Abrar, Dezra, Samuel
Query pemeriksaan: [`sql/mutu.sql`](sql/mutu.sql) dan [`sql/mutu_rincian.sql`](sql/mutu_rincian.sql) (hanya membaca). Hasil: [`sql/hasil/mutu.csv`](sql/hasil/mutu.csv), [`sql/hasil/mutu_rincian.csv`](sql/hasil/mutu_rincian.csv). Pembersihan: [`etl/bersihkan.sql`](etl/bersihkan.sql).

## Jumlah baris sebelum dan sesudah

| Tabel | Sebelum (staging, dari CSV) | Sesudah (tabel akhir) | Selisih |
|---|---|---|---|
| kemiskinan | 612 | 612 | 0 |
| tpt | 540 | 540 | 0 |
| rls | 252 | 252 | 0 |
| wilayah (turunan) | – | 36 | – |
| tahun (turunan) | – | 17 | – |

Tidak ada baris yang dibuang pada pemuatan ini, karena masalah format sudah ditangani saat data diambil dari situs BPS (lihat bagian terakhir). Aturan pembuangan tetap ada di `etl/bersihkan.sql`, sehingga bila tahun baru ditambahkan dengan baris ganda atau nilai rusak, baris itu tersaring dan jumlah "sesudah" akan berbeda.

## Hasil pemeriksaan

| # | Masalah | Temuan | Penanganan |
|---|---|---|---|
| 1 | Baris ganda (tahun, kode) | 0 di ketiga tabel | Aturan `row_number() … urut = 1` tetap dipasang |
| 2 | Nilai kosong | 0 di ketiga tabel | – |
| 3 | Nilai di luar rentang (P0/TPT di luar 0–100, RLS di luar 0–20, garis kemiskinan atau jumlah ≤ 0, tahun di luar 2010–2026) | 0 | Batas yang sama dipasang sebagai `CHECK` di `skema/skema.sql` |
| 4 | Ejaan nama berbeda untuk kode yang sama, atau spasi berlebih | 0 (36 kode, masing-masing satu ejaan sepanjang 17 tahun) | Nama di-`trim`; bila kelak berbeda, dipakai nama tahun terakhir |
| 5 | Desimal koma (format situs BPS: `9,21`) | 0 di CSV | Sudah diubah ke titik saat pengambilan; `bersihkan.sql` tetap mengganti koma bila muncul |
| 6 | Kode TPT/RLS tanpa pasangan di tabel kemiskinan | 0 | Dijaga oleh `REFERENCES wilayah` |
| 7 | Pasangan wilayah-tahun tidak tersedia | TPT: 72 dari 612 (tahun **2016** dan **2026** tidak ada di tabel BPS). RLS: 360 dari 612 (tabel BPS hanya **2020–2026**) | **Dibiarkan kosong, tidak ditebak.** Tabel `tahun` punya kolom `ada_tpt` dan `ada_rls`. Analisis diagnostik memakai 2025, tahun terakhir yang punya ketiganya |
| 8 | Jumlah penduduk miskin provinsi ≠ jumlah 35 kab/kota (selisih > 0,15 ribu) | 4 tahun: 2010 (+0,40), 2014 (−0,18), 2017 (−0,18), 2018 (+0,30) ribu jiwa. Selisih tahun lain ≤ 0,10 | **Dibiarkan.** Selisih di bawah 0,01% total dan berasal dari pembulatan di tabel BPS. Angka provinsi selalu diambil dari baris `3300`, bukan dijumlahkan |
| 9 | Lonjakan P0 > 3 poin dalam setahun | 2: Banyumas −3,55 dan Purbalingga −3,18 poin (2017→2018) | **Dibiarkan**, karena angka resmi BPS dan sesuai penurunan provinsi terbesar (−1,69 poin) pada tahun yang sama. Dicatat sebagai batas model prediktif di TK3 |

## Masalah yang ditemukan saat pengambilan data (6 Des 2026)
Dicatat di `LOG-AI.md`: pada putaran pertama, TPT 2010 & 2012 dan RLS 2020 & 2022 terbaca kosong karena tabel di situs belum selesai dimuat → diambil ulang, lalu checksum per tahun cocok dengan tabel BPS (0 selisih untuk 17 + 15 + 7 tahun). Desimal koma diubah ke titik, dan baris provinsi `3300` disimpan dengan kode yang sama agar bisa dipisahkan lewat `wilayah.jenis`.

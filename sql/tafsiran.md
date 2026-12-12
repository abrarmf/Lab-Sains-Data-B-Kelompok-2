# Hasil dan tafsiran query (TK2)

Database: `lentera.duckdb` dari `python etl/muat.py`. Semua hasil dibuat ulang oleh `python sql/jalankan.py` ke [`hasil/`](hasil/).
Penanggung jawab: Abrar (D1–D5), Dezra (G1–G3) · 12 Des 2026 · direview: Abrar, Dezra, Samuel

## Deskriptif: apa yang terjadi?

| Query | Hasil | Tafsiran |
|---|---|---|
| [D1 tren provinsi](deskriptif/D1-tren-provinsi.sql) → [CSV](hasil/D1-tren-provinsi.csv) | P0 16,11% (2010) → 9,21% (2026); jumlah miskin 5.217,2 → 3.285,43 ribu; P0 naik hanya pada 2011, 2020, dan 2021 | Kemiskinan Jawa Tengah turun hampir 7 poin dalam 16 tahun, tetapi pandemi menghapus kira-kira tiga tahun kemajuan (P0 2021 = 11,79%, kembali di atas angka 2018 = 11,32%). Penurunan terbesar terjadi 2017→2018 (−1,69 poin). |
| [D2 peringkat 2026](deskriptif/D2-peringkat-2026.sql) → [CSV](hasil/D2-peringkat-2026.csv) | 10 teratas semuanya kabupaten; Brebes 13,89% (4,68 poin di atas provinsi), lalu Kebumen, Wonosobo, Banjarnegara, Pemalang | Wilayah berisiko tinggi terkumpul di kabupaten, terutama Jawa Tengah bagian barat dan selatan. Inilah daftar awal untuk keputusan prioritas. |
| [D3 perubahan 2010–2026](deskriptif/D3-perubahan-2010-2026.sql) → [CSV](hasil/D3-perubahan-2010-2026.csv) | Semua 35 wilayah turun. Terbesar Purbalingga −12,13 poin; terkecil Kota Semarang −1,81 dan Kudus −2,60 | Wilayah yang dulu paling miskin turun paling banyak, tetapi sebagian besar (Wonosobo, Kebumen, Brebes) tetap di 10 teratas 2026. |
| [D4 konsentrasi jumlah miskin](deskriptif/D4-konsentrasi-jumlah-miskin.sql) → [CSV](hasil/D4-konsentrasi-jumlah-miskin.csv) | Brebes sendiri 7,70% penduduk miskin provinsi; 10 wilayah teratas = 47,91% | Hampir separuh penduduk miskin tinggal di 10 kabupaten. Banyumas, Cilacap, Grobogan, Magelang, dan Demak masuk daftar ini walaupun P0-nya tidak di 10 teratas, karena penduduknya besar. Ini alasan indeks prioritas memakai P0 **dan** jumlah. |
| [D5 sebaran per tahun](deskriptif/D5-sebaran-per-tahun.sql) → [CSV](hasil/D5-sebaran-per-tahun.csv) | Simpangan baku P0 antarwilayah 4,81 (2010) → 2,79 (2026); median 14,67 → 8,65; 14–17 wilayah selalu di atas angka provinsi | Jarak antarwilayah menyempit, tetapi jumlah wilayah di atas angka provinsi tidak berkurang. |

## Diagnostik: mengapa?

Setiap query diagnostik membandingkan dua kelompok atau dua waktu. Hasilnya **asosiasi antarwilayah**, bukan bukti sebab-akibat.

| Query | Dugaan | Hasil | Tafsiran dan penjelasan lain |
|---|---|---|---|
| [G1 P0 menurut lama sekolah](diagnostik/G1-p0-menurut-lama-sekolah.sql) → [CSV](hasil/G1-p0-menurut-lama-sekolah.csv) | Lama sekolah (RLS) rendah ↔ P0 tinggi | Rata-rata P0 2025: RLS rendah 10,59%, sedang 9,73%, tinggi 7,07% | **Didukung.** P0 turun bertahap mengikuti tertil RLS; selisih rendah vs tinggi 3,5 poin. Penjelasan lain: kelompok RLS tinggi berisi **semua 6 kota**, jadi sebagian selisih bisa karena sifat perkotaan (upah, akses layanan), bukan pendidikan saja. |
| [G2 P0 menurut pengangguran](diagnostik/G2-p0-menurut-pengangguran.sql) → [CSV](hasil/G2-p0-menurut-pengangguran.csv) | TPT tinggi ↔ P0 tinggi | Rata-rata P0 2025: TPT di atas median 9,30% vs di bawah median 9,08% (selisih 0,22 poin). Khusus kabupaten: 10,62% vs 9,37% | **Lemah.** Secara keseluruhan hampir tidak ada beda, karena 5 dari 6 kota (P0 rendah, TPT tinggi) ada di kelompok TPT tinggi. Di antara kabupaten saja selisihnya 1,25 poin. Penjelasan lain: TPT hanya menghitung penganggur terbuka; penduduk miskin di desa banyak yang bekerja tetapi berpendapatan rendah. |
| [G3 guncangan pandemi](diagnostik/G3-guncangan-pandemi.sql) → [CSV](hasil/G3-guncangan-pandemi.csv) | Pandemi memukul kota lebih keras | TPT 2019→2020 naik rata-rata 2,95 poin di kota vs 1,81 di kabupaten; tetapi P0 2019→2021 naik 0,60 poin di kota vs 1,04 di kabupaten. P0 naik di **semua** 35 wilayah | **Sebagian.** Kota kehilangan pekerjaan lebih banyak, tetapi kenaikan kemiskinan justru lebih besar di kabupaten. Penjelasan lain: garis kemiskinan dan pola bantuan sosial berbeda antara kota dan kabupaten; enam kota adalah kelompok kecil. |

## Cek manual satu angka
- D1: P0 provinsi 2026 = **9,21%**, sama dengan tabel BPS 2026 yang dibuka ulang 12 Des 2026 dan rilis Pemprov (`01-riset/sumber-data.md` #5).
- D2: Brebes 2026 = **13,89%**, jumlah 252,88 ribu, sama dengan baris `3329 Kabupaten Brebes` di tabel BPS.
- G1 searah dengan korelasi di dasbor (r P0–RLS = −0,68, n = 35).

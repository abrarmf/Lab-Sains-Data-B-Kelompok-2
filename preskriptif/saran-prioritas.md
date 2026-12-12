# Saran prioritas wilayah 2027

Dibuat otomatis oleh `python preskriptif/prioritas.py` dari `lentera.duckdb`. Jangan diedit tangan.
Penanggung jawab: Muhammad Dezra Aria · direview: Abrar, Dezra, Samuel

## Batasan dan aturan
- **Batasan nyata dari keputusan:** tepat **10 kabupaten/kota** didahulukan untuk perhatian dan anggaran tahun 2027 (`01-riset/keputusan-dan-pertanyaan.md`).
- **Indikator:** P0 2026, jumlah penduduk miskin 2026, laju perubahan P0 per tahun 2021–2026, perkiraan P0 2027 (`model/hasil-evaluasi.md`), RLS 2026, TPT 2025. Diskalakan 0–1 (1 = paling butuh perhatian; RLS dibalik).
- **Bobot awal:** p0 30%, jumlah 25%, laju 15%, pred 10%, rls 10%, tpt 10%. Bobot adalah pilihan nilai; di dasbor bisa diubah lewat slider.
- **Arah program:** indikator (selain perkiraan) dengan skor ≥ 0,6 memicu label; maksimal 2 label.
- **Pangsa pagu:** skor × jumlah penduduk miskin, dinormalisasi ke 100% untuk 35 wilayah. Besar pagu sebenarnya diisi pengguna di dasbor; berkas ini hanya memberi persentase.

Catatan: model prediktif yang terpilih adalah pembanding naif (lihat `model/hasil-evaluasi.md`), jadi indikator "perkiraan P0 2027" saat ini sama dengan P0 2026.

## Saran: 10 wilayah yang didahulukan

| # | Wilayah | Skor | P0 (%) | Jumlah miskin (ribu) | Pangsa pagu | Arah program |
|---|---|---|---|---|---|---|
| 1 | Kabupaten Brebes | 89,5 | 13,89 | 252,88 | 12,2% | Graduasi & pemberdayaan ekonomi; Perluas cakupan perlindungan sosial |
| 2 | Kabupaten Pemalang | 74,7 | 13,00 | 169,23 | 6,8% | Graduasi & pemberdayaan ekonomi; Perluas cakupan perlindungan sosial |
| 3 | Kabupaten Banjarnegara | 68,9 | 13,04 | 122,83 | 4,6% | Graduasi & pemberdayaan ekonomi; Pendidikan & keterampilan dewasa |
| 4 | Kabupaten Banyumas | 66,0 | 10,58 | 186,10 | 6,6% | Graduasi & pemberdayaan ekonomi; Perluas cakupan perlindungan sosial |
| 5 | Kabupaten Kebumen | 64,9 | 13,21 | 158,08 | 5,5% | Graduasi & pemberdayaan ekonomi; Perluas cakupan perlindungan sosial |
| 6 | Kabupaten Cilacap | 63,9 | 9,24 | 161,65 | 5,6% | Perluas cakupan perlindungan sosial; Evaluasi program (penurunan lambat) |
| 7 | Kabupaten Purbalingga | 62,4 | 12,45 | 121,71 | 4,1% | Graduasi & pemberdayaan ekonomi; Pendidikan & keterampilan dewasa |
| 8 | Kabupaten Grobogan | 59,7 | 10,36 | 144,63 | 4,6% | Graduasi & pemberdayaan ekonomi; Evaluasi program (penurunan lambat) |
| 9 | Kabupaten Wonosobo | 59,6 | 13,12 | 104,67 | 3,4% | Graduasi & pemberdayaan ekonomi; Pendidikan & keterampilan dewasa |
| 10 | Kabupaten Rembang | 59,3 | 12,83 | 84,50 | 2,7% | Graduasi & pemberdayaan ekonomi; Pendidikan & keterampilan dewasa |

Sepuluh wilayah ini memuat **45,8%** penduduk miskin kab/kota dan menerima **55,9%** pagu bila pembagian di atas dipakai.

## Uji aturan pada masa lalu

Aturan dijalankan pada tahun asal 2022–2025 hanya dengan data sampai tahun itu (perkiraan diambil dari tebakan model pada masa uji), lalu dicocokkan dengan angka BPS tahun berikutnya. Pembanding: cara sederhana "pilih 10 wilayah dengan P0 tertinggi tahun ini".

| Tahun asal → hasil | Aturan | Cakupan penduduk miskin tahun berikutnya | Dari 10 P0 tertinggi tahun berikutnya, yang terpilih |
|---|---|---|---|
| 2022 → 2023 | indeks prioritas (bobot awal) | 44,7% | 7 |
| 2022 → 2023 | 10 P0 tertinggi tahun ini | 43,5% | 10 |
| 2023 → 2024 | indeks prioritas (bobot awal) | 46,6% | 8 |
| 2023 → 2024 | 10 P0 tertinggi tahun ini | 43,5% | 10 |
| 2024 → 2025 | indeks prioritas (bobot awal) | 47,1% | 7 |
| 2024 → 2025 | 10 P0 tertinggi tahun ini | 43,2% | 10 |
| 2025 → 2026 | indeks prioritas (bobot awal) | 47,1% | 7 |
| 2025 → 2026 | 10 P0 tertinggi tahun ini | 43,3% | 10 |
| **Rata-rata** | indeks prioritas | **46,4%** | **7,25** |
| **Rata-rata** | 10 P0 tertinggi | **43,4%** | **10,00** |

## Tafsiran
- Indeks prioritas menjangkau rata-rata **46,4%** penduduk miskin tahun berikutnya, dibanding **43,4%** bila hanya memilih 10 P0 tertinggi, karena indeks juga menimbang jumlah orang.
- Sebagai gantinya, indeks menangkap rata-rata **7,25** dari 10 wilayah dengan P0 tertinggi tahun berikutnya, dibanding **10,00** untuk cara sederhana. Cara sederhana unggul di ukuran ini karena daftar 10 P0 tertinggi hampir tidak berubah antartahun (pada 2022–2026 isinya sama persis; lihat juga persistensi peringkat di dasbor).
- Mana yang lebih baik bergantung pada tujuan rapat: menjangkau **paling banyak orang** (indeks) atau **wilayah dengan tingkat tertinggi** (P0 saja). Pilihan itu tetap milik perencana; dasbor menyediakan slider bobot.
- Aturan ini tidak mengukur efektivitas program; data penerima bantuan tidak dipakai.

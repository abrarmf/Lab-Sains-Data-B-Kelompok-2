# Sumber data

Penanggung jawab: Abrar Mohammad Fathur · semua sumber dibuka lewat browser pada 6 Des 2026 · direview: Abrar, Dezra, Samuel

| # | Sumber | Penerbit | Isi yang dipakai | Cara ambil | Lisensi / syarat | Frekuensi | Data pribadi | Volume |
|---|---|---|---|---|---|---|---|---|
| 1 | [Kemiskinan Menurut Kabupaten/Kota di Provinsi Jawa Tengah](https://jateng.bps.go.id/id/statistics-table/2/MzQjMg==/kemiskinan-menurut-kabupaten-kota-di-provinsi-jawa-tengah.html) | BPS Provinsi Jawa Tengah | Garis kemiskinan (Rp/kapita/bln), jumlah penduduk miskin (ribu), P0 (%) | Tabel dinamis di situs BPS: pilih tahun satu per satu, salin isi tabel (17 kali, tidak massal). Endpoint JSON resmi butuh WebAPI key, jadi tidak dipakai | [Syarat dan Ketentuan BPS](https://jateng.bps.go.id/id/term-of-use) (dibaca 6 Des 2026): bebas dipakai, termasuk komersial; wajib menyebut judul, tanggal akses, tautan; tidak boleh menyiratkan dukungan BPS | Tahunan (Maret); tabel 2026 diperbarui 21 Okt 2026 | Tidak (agregat wilayah) | 612 baris (36 wilayah × 17 tahun, 2010–2026) |
| 2 | [Tingkat Pengangguran Terbuka (TPT) Menurut Kabupaten/Kota](https://jateng.bps.go.id/id/statistics-table/2/NjQjMg==/tingkat-pengangguran-terbuka--tpt--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html) | BPS Provinsi Jawa Tengah | TPT (%) Agustus | Sama dengan #1 | Sama dengan #1 | Tahunan (Agustus) | Tidak | 540 baris (2010–2025; **2016 tidak tersedia** di pilihan tahun) |
| 3 | [[IPM] Rata-rata Lama Sekolah Menurut Kabupaten/Kota](https://jateng.bps.go.id/id/statistics-table/2/MjQxNCMy/-indikator-strategis---ipm--rata-rata-lama-sekolah--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html) | BPS Provinsi Jawa Tengah | RLS (tahun) | Sama dengan #1 | Sama dengan #1 | Tahunan | Tidak | 252 baris (pilihan tahun hanya 2020–2026) |
| 4 | [geojson-political-indonesia](https://github.com/rifani/geojson-political-indonesia), berkas `IDN_adm_2_kabkota.json` | rifani (GitHub), dari GADM | Batas 35 kab/kota Jawa Tengah | `git clone`, disaring ke Jawa Tengah, diberi kode BPS (`data/peta/`) | GADM: bebas untuk akademik/non-komersial, tidak boleh dijual ulang | Statis (batas lama) | Tidak | 35 poligon |
| 5 | [Portal Pemprov Jateng — "Kemiskinan di Jateng Turun, Ekonomi Tumbuh 5,71 Persen"](https://jatengprov.go.id/publik/kemiskinan-di-jateng-turun-ekonomi-tumbuh-571-persen/) (5 Agt 2026) | Pemerintah Provinsi Jawa Tengah | Pembanding: P0 Maret 2026 = 9,21%, 3,29 juta orang | Dibaca | Berita pemerintah | Sekali | Tidak | – |

## Volume sumber utama
Syarat kelas: sekitar 500 baris, atau runtun waktu minimal 24 periode. Sumber #1 memberi **612 baris** (36 wilayah × 17 tahun) → memenuhi syarat baris. Runtunnya hanya 17 periode tahunan per wilayah, jadi model prediktif di TK3 diuji pada **35 wilayah sekaligus** (35 × 4 tahun uji = 140 tebakan), bukan satu runtun.

## Pemeriksaan validitas
- **Checksum:** untuk setiap tahun, jumlah kolom garis kemiskinan, jumlah miskin, dan P0 dihitung di browser dari tabel BPS, lalu dihitung lagi dari CSV di repo. 17 dari 17 tahun cocok (0 selisih). Hal yang sama dilakukan untuk TPT (15 tahun) dan RLS (7 tahun).
- **Cek ulang 12 Des 2026:** tabel 2026 dibuka lagi di panel browser; 108 nilai (36 wilayah × 3 kolom) sama persis dengan CSV.
- **Pembanding luar:** P0 provinsi di tabel (2020: 11,41; 2021: 11,79; 2022: 10,93; 2023: 10,77; 2026: 9,21) sama dengan angka di judul Berita Resmi Statistik BPS Jateng dan rilis Pemprov (#5). TPT provinsi 2020: 6,48; 2021: 5,95; 2022: 5,57 sama dengan judul rilis BPS.

## Sumber yang dilihat tetapi tidak dipakai
- **Satu Data Jawa Tengah** (`data.jatengprov.go.id`, API CKAN): pencarian "penduduk miskin" memberi 333 dataset, tetapi sebagian besar berupa berkas XLSX per kabupaten per tahun (mis. Kudus, Brebes 2017) dengan format berbeda-beda. Tidak dipakai karena tabel BPS (#1) sudah memuat 35 wilayah dalam satu format.
- **WebAPI BPS** (`webapi.bps.go.id`): butuh kunci pendaftaran; tidak diperlukan karena tabel bisa dibaca langsung.

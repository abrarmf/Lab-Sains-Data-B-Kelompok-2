# LOG-AI.md

Catatan setiap pekerjaan AI yang hasilnya masuk repo. **"Dicek"** berisi apa yang diperiksa dan apa yang diperbaiki. Baris **"Dicek manusia"** wajib diisi anggota yang memeriksa; isi berkas tanpa pemeriksaan manusia belum dianggap final.
Log P8–P10 (proyek NusaX) ada di riwayat git (`laporan/`, dihapus 6 Des 2026). Log TK1 tetap di bawah, bagian "Arsip TK1".

---

## 6 Des 2026, Abrar — ganti proyek ke kemiskinan Jawa Tengah (harness: Claude Code)
Perintah: "Buat website seperti contoh HTML ini dengan data yang valid dan bisa dianalisis (deskriptif, diagnostik, prediktif, preskriptif) tentang kemiskinan atau anak tidak sekolah di Jawa Tengah. Beri penjelasan analisis di setiap halaman, sertakan file data dan link sumber, buat nama dan tampilan yang tidak meniru contoh, pakai 21st.dev dan ui-ux-pro-max, beri kredit anggota di footer. Rapikan GitHub dan perbarui setiap folder."
Hasil   : AI memilih **kemiskinan** karena BPS Jateng punya tabel kab/kota yang konsisten 2010–2026. Nama: **Lentera Jateng**.
Dicek   : Proyek TK1 (harga bumbu) dan P8–P10 tidak hilang: ada di riwayat git dan, setelah Release, di tag `tugas-1`.
Dicek manusia: _(isi — kelompok setuju ganti topik?)_

## 6 Des 2026, Abrar — pengambilan data BPS (`data/bersih/`)
Perintah: "Ambil tabel kemiskinan kab/kota, TPT, dan RLS dari situs BPS Jateng untuk semua tahun yang tersedia, simpan sebagai CSV, lalu cocokkan dengan sumber."
Hasil   : kemiskinan 612 baris (2010–2026), TPT 540 baris (2010–2025 tanpa 2016), RLS 252 baris (2020–2026). Tabel dibaca lewat panel browser, satu tahun per permintaan.
Dicek   : Checksum per tahun (jumlah tiap kolom) dari tabel di browser vs CSV di repo: **0 selisih** untuk 17 + 15 + 7 tahun. P0 provinsi 2020/2021/2022/2023/2026 = 11,41/11,79/10,93/10,77/9,21, sama dengan judul rilis BPS dan Pemprov. Masalah yang ditemukan: putaran pertama TPT 2010 & 2012 dan RLS 2020 & 2022 terbaca kosong karena tabel belum selesai dimuat → diambil ulang dan dicek ulang.
Dicek manusia: _(isi — Samuel: buka tabel BPS, pilih 3 wilayah × 2 tahun acak, cocokkan dengan CSV)_

## 6 Des 2026, Abrar — peta (`data/peta/jateng_kabkota.geojson`)
Perintah: "Cari batas kab/kota Jawa Tengah yang bisa dipakai, beri kode BPS."
Hasil   : 35 poligon dari GADM via `rifani/geojson-political-indonesia`; nama GADM dipetakan ke nama BPS (mis. `Salatiga` Kotamadya → `Kota Salatiga`), 35 kode unik.
Dicek   : Lisensi GADM = akademik/non-komersial, dicatat di README dan dasbor. Kepulauan Karimunjawa tidak digambar agar peta tidak mengecil (dicatat di bawah peta).
Dicek manusia: _(isi)_

## 6 Des 2026, Abrar — analisis 4 lapis (`analisis/bangun_data.py`)
Perintah: "Hitung deskriptif, diagnostik (korelasi, regresi, guncangan pandemi, persistensi), prediktif dengan backtest vs naif, dan bahan indeks prioritas."
Hasil   : r(P0, RLS) = −0,68; r(P0, TPT) = 0,16 (p = 0,36); regresi P0 ~ RLS + TPT R² = 0,46; ρ peringkat 2010–2026 = 0,94. Backtest 350 tebakan: naif MAE 0,571, drift teredam 0,553 (terpilih, 3,2% lebih baik), drift 5 th 0,572, log-linear 0,620. Perkiraan P0 provinsi 2027 = 8,95% (7,84–9,74).
Dicek   : Perkiraan provinsi dihitung ulang dengan tangan: 9,21 + 0,5 × rata-rata(−0,30; −0,99; −0,27) = 8,95 ✓. Teks awal di dasbor menyebut "lonjakan 2020" pada grafik galat per tahun, padahal lonjakan terbesar di **2018** (MAE ±1,5) → **diperbaiki**. Klaim "kenaikan pengangguran paling tajam di kota" dicek: rata-rata ΔTPT kota 2,95 vs kabupaten 1,81 poin → teks diganti dengan angka itu. Keterbatasan dicatat: memilih model dari backtest yang sama sedikit menguntungkan model terpilih.
Dicek manusia: _(isi — Abrar/Dezra: jalankan `python3 analisis/bangun_data.py`, cocokkan angka cetakan dengan dasbor)_

## 6 Des 2026, Abrar — dasbor (`dasbor/`)
Perintah: "Rancang dasbor dengan ui-ux-pro-max dan referensi 21st.dev; nama dan tampilan tidak meniru contoh."
Hasil   : `templat.html` (sidebar navigasi, 6 halaman: Ringkasan & peta, Deskriptif, Diagnostik, Prediktif, Preskriptif, Data & sumber), `index.html` 247 KB dengan data tertanam; diterbitkan juga sebagai artifact Claude.
Dicek   : Dirender di Chrome tanpa layar pada 1366 px dan 390 px, semua halaman, tanpa error JavaScript. Ditemukan dan diperbaiki: tata letak desktop rusak (elemen latar menu masuk grid), sparkline garis kemiskinan meluber, teks grafik terlalu kecil di kartu sempit (lebar grafik kini mengikuti wadah), label sumbu Y "1, 1, 1" di grafik guncangan pandemi. Unduhan CSV memakai kapabilitas `downloads` di artifact, dengan cadangan Blob saat berkas dibuka langsung. Kredit footer persis sesuai permintaan.
Dicek manusia: _(isi — Dezra & Samuel: buka `dasbor/index.html` di laptop dan HP, coba slider, pilih wilayah, unduh 1 CSV)_

## 6 Des 2026, Abrar — dokumen proyek
Perintah: "Perbarui setiap folder sesuai proyek ini."
Hasil   : README (Papan Status baru), AGENTS.md (tujuan + aturan 6–9 baru), KENAPA-KAMI v2, 01-riset (keputusan, sumber data, riset kreatif, bukti baru), kamus-data, HARNESS & SKILL-TERPASANG (tambahan), anggota (peran). Dihapus: `laporan/`, `notebook/`, `sql/`, data NusaX, sampel PIHPS, tangkapan layar TK1.
Dicek   : Semua angka di dokumen disalin dari keluaran `bangun_data.py`. Sumber yang belum dibuka (dasbor pemerintah lain) ditulis "perlu dicek", tidak dikutip.
Dicek manusia: _(isi)_

---

# Arsip TK1 (proyek harga bumbu, 26 Nov 2026)

## 26 Nov 2026, Abrar (harness: Claude Code)
Perintah: "Baca instruksi Tugas Kecil 1 di slide atlas.stdsquare.com/tambahan/lab-sains-data/tk1, lalu kerjakan semua yang diminta. Dataset boleh di luar Semarang, lebih baik tetap di Indonesia."
Hasil   : AI membaca 34 slide, lalu menanyakan dua hal ke Abrar: topik (dipilih: **harga pangan untuk warung makan**) dan repo (dipilih: **repo lama** `Lab-Sains-Data-B-Kelompok-2`, bukan repo baru `lds-k02-…`).
Dicek   : Nama repo tidak mengikuti pola slide 3 (`lds-k<nomor>-<nama-proyek>`). Ini keputusan kelompok dan dicatat di README.
Dicek manusia: _(isi)_

## 26 Nov 2026, Abrar — sumber data (`01-riset/sumber-data.md`)
Perintah: "Kami butuh data untuk pertanyaan berikut: [4 pertanyaan]. Usulkan sumber data. Untuk tiap sumber tulis: tautan, penerbit, cara mengambil, lisensi atau syarat pakai, frekuensi pembaruan, dan apakah memuat data pribadi. Tandai sumber yang Anda tidak yakin masih ada."
Hasil   : 6 sumber. AI membuka tiap sumber lewat browser: PIHPS BI, Panel Harga Bapanas, SKB libur 2026 (setneg.go.id), BMKG data terbuka, BPS Kota Semarang, dan data warung mitra.
Dicek   : 0 dari 6 tidak ada. **2 dari 6 (33%) informasinya salah dan dikoreksi**: (1) parameter "harga konsumen" Panel Harga yang ditebak AI ternyata mengembalikan data *Produsen*; (2) laporan mingguan PIHPS punya label minggu tidak berurutan → beralih ke data harian. Lisensi PIHPS **bukan lisensi terbuka** (hanya "Hak Cipta © … Semua Hak Dilindungi") → repo hanya memuat sampel 100 baris; izin/konfirmasi ke BI masih perlu diminta. Ketentuan pakai BPS **belum dibaca**.
Dicek manusia: _(isi — buka ulang 6 tautan, cocokkan kolom lisensi & frekuensi)_

## 26 Nov 2026, Abrar — volume dan sampel PIHPS (`data/sampel/pihps_semarang_sampel.csv`)
Perintah: "Ambil data harian PIHPS Kota Semarang, pasar tradisional, 2021–2026. Hitung jumlah baris terisi dan jumlah minggu. Ambil 5 komoditas × 20 hari kerja terakhir sebagai sampel."
Hasil   : 30.930 harga terisi (21 komoditas × 1.473 hari kerja, 4 Jan 2021 – 26 Nov 2026), 307 minggu. Sampel 100 baris. Statistik mingguan: cabai rawit merah berubah ≥ 10% dari minggu sebelumnya pada 151 minggu, cabai merah keriting 125, bawang merah 54, bawang putih 6, beras medium I 0.
Dicek   : Isi CSV yang ditulis di repo dicocokkan dengan data di browser: 100 baris dan **jumlah harga 4.110.750 sama persis**. Satu hari kosong untuk minyak goreng. Data diambil lewat permintaan JSON yang dipakai halaman PIHPS sendiri, per tahun (tidak massal).
Dicek manusia: _(isi — buka PIHPS, pilih Jawa Tengah › Kota Semarang, cocokkan 3 harga acak di sampel)_

## 26 Nov 2026, Abrar — keputusan dan 4 pertanyaan (`01-riset/keputusan-dan-pertanyaan.md`)
Perintah: "Ini keputusan dan empat pertanyaan analitik kami: [tempel]. Untuk tiap pertanyaan, jelaskan apakah jawabannya membantu keputusan itu. Tandai pertanyaan yang jawabannya tidak akan mengubah keputusan. Jangan menambah pertanyaan baru."
Hasil   : Beras ditandai **tidak mengubah keputusan** (0 minggu berubah ≥ 10%) → dikeluarkan dari keputusan, tetap sebagai pembanding. "Musim hujan" tidak bisa diuji dengan data cuaca (BMKG tanpa riwayat) → diuji sebagai bulan Nov–Mar. Pertanyaan preskriptif ditambah 3 batasan.
Dicek   : Semua angka di berkas berasal dari hitungan PIHPS di atas.
Dicek manusia: Dezra, kalimat keputusan sudah dibaca, menyebut siapa dan kapan.

## 26 Nov 2026, Abrar — riset kreatif dan KENAPA-KAMI (`01-riset/riset-kreatif.md`, `KENAPA-KAMI.md`)
Perintah: "Keputusan kami: [tempel]. Cari dasbor, templat, atau fitur aplikasi yang sudah membantu keputusan serupa. Untuk tiap temuan beri tautan, siapa pembuatnya, dan pertanyaan apa yang bisa dijawabnya."
Hasil   : 3 temuan dibuka dan diberi tangkapan layar: PIHPS + aplikasi Harga Pangan Nasional, Panel Harga Bapanas, dan majoo (Starter Rp249.000/outlet/bulan belum PPN).
Dicek   : Harga majoo dicek di halaman resminya (tangkapan layar). Kutipan ulasan Play Store hanya diparafrasekan dan dicocokkan dengan tangkapan layar; **nama pengulas dan foto akun disamarkan** sebelum disimpan. Aplikasi lain yang muncul di pencarian tetapi tidak dibuka (mis. Info Pangan Jakarta) **tidak dikutip**. Klaim penghematan rupiah **sengaja tidak ditulis** karena belum diuji.
Dicek manusia: Dezra, KENAPA-KAMI dan riset kreatif sudah dibaca, isinya sesuai.

## 26 Nov 2026, Abrar — kamus data (`kamus-data.md`)
Perintah: "Baca data/sampel/pihps_semarang_sampel.csv. Buat kamus data: kolom, tipe, arti, contoh nilai."
Hasil   : 7 kolom.
Dicek   : Draf awal menulis bahwa PIHPS "tidak mencatat libur nasional" dan bahwa baris kategori adalah "rata-rata sub-komoditas". **Keduanya belum terbukti, jadi dihapus**. Diganti dengan fakta dari FAQ PIHPS (pencacahan Senin–Jumat) dan dari struktur data (`level` 1/2).
Dicek manusia: Samuel — 7 kolom kamus data dicocokkan dengan CSV. Nama kolom, tipe data, arti, dan contoh nilai sesuai.

## 26 Nov 2026, Abrar — skill (`SKILL-TERPASANG.md`)
Perintah: "Baca seluruh isi folder skill ini, termasuk skripnya. Daftar setiap perintah yang mengakses internet, membaca kunci atau token, atau menghapus berkas. Kutip baris aslinya."
Hasil   : 4 kandidat dari 4 repo GitHub (`anthropics/skills`, `duckdb/duckdb-skills`, `oaustegard/claude-skills`, `motherduckdb/agent-skills`). xlsx dipasang dan di-commit; duckdb dipasang di laptop saja; 2 ditolak.
Dicek   : Nomor baris yang dikutip dicek ulang dengan `grep -n`. Uji xlsx dijalankan dua kali (tanpa/dengan skill); `recalc.py` menunjukkan 0 error, dan versi tanpa awalan `_xlfn.` menunjukkan 10 `#NAME?`. **Skill duckdb belum diuji** (DuckDB CLI tidak tersedia).
Dicek manusia: _(isi — Samuel: buka `00-admin/bukti/uji-skill-xlsx/` dan bandingkan kedua berkas)_

## 26 Nov 2026, Abrar — sambungan Google Sheets (`HARNESS.md`)
Perintah: "Buat lembar Google Sheets berisi tabel sumber data, lalu baca kembali dan laporkan jumlah baris dan kolomnya."
Hasil   : Lembar "LDS K02 - Inventaris Sumber Data (TK1)"; AI melaporkan A1:G7, yaitu 7 baris × 7 kolom.
Dicek   : Konektor Google Sheets tidak tersedia; dipakai konektor Google Drive (unggah CSV → dikonversi).
Dicek manusia: _(isi — buka lembar, hitung baris/kolom, simpan tangkapan layar ke `00-admin/bukti/sambungan-sheets.png`)_

## 26 Nov 2026, Abrar — Paket Dasar (`AGENTS.md`, `.gitignore`, `00-admin/anggota.md`, README)
Perintah: "Susun AGENTS.md dengan empat bagian: tujuan proyek, aturan AI dan data, struktur folder, kebiasaan mengisi Log AI."
Hasil   : AGENTS.md baru (aturan P8–P10 dipindah ke bagian arsip), `.gitignore` memuat `.env` dan `data/mentah/`, anggota.md tanpa nomor HP, README dengan Papan Status.
Dicek   : Draf aturan 6 menulis "Data PIHPS lengkap disimpan di sana", padahal belum ada yang mengunduhnya. **Diperbaiki** menjadi "bila diunduh".
Dicek manusia: _(isi — uji di sesi baru: tanya "Apa aturan data pribadi di proyek ini?" dan cocokkan jawabannya dengan aturan 4)_

### Pencegahan jebakan TK1 (slide 29)
Jebakan yang paling mungkin menimpa kelompok ini: **semua commit dari satu akun** (karena harness dipakai dari akun Abrar). Pencegahan: Dezra dan Samuel melakukan uji commit di `00-admin/anggota.md` dari akun masing-masing, dan menjadi *reviewer* Pull Request TK1 sebelum merge.

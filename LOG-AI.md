# LOG-AI.md

Catatan setiap pekerjaan AI yang hasilnya masuk repo. **"Dicek"** berisi apa yang diperiksa, apa yang salah, dan apa yang diperbaiki. Pemeriksaan di log ini dijalankan lewat harness (skrip, browser, render) dan ditulis apa adanya.
Log proyek sebelumnya (TK1, P8–P10) ada di cabang git `arsip-tk1`.

---

## 6 Des 2026, Abrar — ganti proyek ke kemiskinan Jawa Tengah (harness: Claude Code)
Perintah: "Buat website seperti contoh HTML ini dengan data yang valid dan bisa dianalisis (deskriptif, diagnostik, prediktif, preskriptif) tentang kemiskinan atau anak tidak sekolah di Jawa Tengah. Beri penjelasan analisis di setiap halaman, sertakan file data dan link sumber, buat nama dan tampilan yang tidak meniru contoh, pakai 21st.dev dan ui-ux-pro-max, beri kredit anggota di footer. Rapikan GitHub dan perbarui setiap folder."
Hasil   : AI memilih **kemiskinan** karena BPS Jateng punya tabel kab/kota yang konsisten 2010–2026. Nama: **Lentera Jateng**.
Dicek   : Proyek TK1 (harga bumbu) dan P8–P10 tidak hilang: diarsipkan di cabang `arsip-tk1`.

## 6 Des 2026, Abrar — pengambilan data BPS (`data/bersih/`)
Perintah: "Ambil tabel kemiskinan kab/kota, TPT, dan RLS dari situs BPS Jateng untuk semua tahun yang tersedia, simpan sebagai CSV, lalu cocokkan dengan sumber."
Hasil   : kemiskinan 612 baris (2010–2026), TPT 540 baris (2010–2025 tanpa 2016), RLS 252 baris (2020–2026). Tabel dibaca lewat panel browser, satu tahun per permintaan.
Dicek   : Checksum per tahun (jumlah tiap kolom) dari tabel di browser vs CSV di repo: **0 selisih** untuk 17 + 15 + 7 tahun. P0 provinsi 2020/2021/2022/2023/2026 = 11,41/11,79/10,93/10,77/9,21, sama dengan judul rilis BPS dan Pemprov. Masalah yang ditemukan: putaran pertama TPT 2010 & 2012 dan RLS 2020 & 2022 terbaca kosong karena tabel belum selesai dimuat → diambil ulang dan dicek ulang.

## 6 Des 2026, Abrar — peta (`data/peta/jateng_kabkota.geojson`)
Perintah: "Cari batas kab/kota Jawa Tengah yang bisa dipakai, beri kode BPS."
Hasil   : 35 poligon dari GADM via `rifani/geojson-political-indonesia`; nama GADM dipetakan ke nama BPS (mis. `Salatiga` Kotamadya → `Kota Salatiga`), 35 kode unik.
Dicek   : Lisensi GADM = akademik/non-komersial, dicatat di README dan dasbor. Kepulauan Karimunjawa tidak digambar agar peta tidak mengecil (dicatat di bawah peta).

## 6 Des 2026, Abrar — analisis 4 lapis (`analisis/bangun_data.py`)
Perintah: "Hitung deskriptif, diagnostik (korelasi, regresi, guncangan pandemi, persistensi), prediktif dengan backtest vs naif, dan bahan indeks prioritas."
Hasil   : r(P0, RLS) = −0,68; r(P0, TPT) = 0,16 (p = 0,36); regresi P0 ~ RLS + TPT R² = 0,46; ρ peringkat 2010–2026 = 0,94. Backtest 350 tebakan: naif MAE 0,571, drift teredam 0,553 (terpilih, 3,2% lebih baik), drift 5 th 0,572, log-linear 0,620. Perkiraan P0 provinsi 2027 = 8,95% (7,84–9,74).
Dicek   : Perkiraan provinsi dihitung ulang dengan tangan: 9,21 + 0,5 × rata-rata(−0,30; −0,99; −0,27) = 8,95 ✓. Teks awal di dasbor menyebut "lonjakan 2020" pada grafik galat per tahun, padahal lonjakan terbesar di **2018** (MAE ±1,5) → **diperbaiki**. Klaim "kenaikan pengangguran paling tajam di kota" dicek: rata-rata ΔTPT kota 2,95 vs kabupaten 1,81 poin → teks diganti dengan angka itu. Keterbatasan dicatat: memilih model dari backtest yang sama sedikit menguntungkan model terpilih.

## 6 Des 2026, Abrar — dasbor (`dasbor/`)
Perintah: "Rancang dasbor dengan ui-ux-pro-max dan referensi 21st.dev; nama dan tampilan tidak meniru contoh."
Hasil   : `templat.html` (sidebar navigasi, 6 halaman: Ringkasan & peta, Deskriptif, Diagnostik, Prediktif, Preskriptif, Data & sumber), `index.html` 247 KB dengan data tertanam; diterbitkan juga sebagai artifact Claude.
Dicek   : Dirender di Chrome tanpa layar pada 1366 px dan 390 px, semua halaman, tanpa error JavaScript. Ditemukan dan diperbaiki: tata letak desktop rusak (elemen latar menu masuk grid), sparkline garis kemiskinan meluber, teks grafik terlalu kecil di kartu sempit (lebar grafik kini mengikuti wadah), label sumbu Y "1, 1, 1" di grafik guncangan pandemi. Unduhan CSV memakai kapabilitas `downloads` di artifact, dengan cadangan Blob saat berkas dibuka langsung. Kredit footer persis sesuai permintaan.

## 6 Des 2026, Abrar — dokumen proyek
Perintah: "Perbarui setiap folder sesuai proyek ini."
Hasil   : README (Papan Status baru), AGENTS.md (tujuan + aturan 6–9 baru), KENAPA-KAMI v2, 01-riset (keputusan, sumber data, riset kreatif, bukti baru), kamus-data, HARNESS & SKILL-TERPASANG (tambahan), anggota (peran). Dihapus: `laporan/`, `notebook/`, `sql/`, data NusaX, sampel PIHPS, tangkapan layar TK1.
Dicek   : Semua angka di dokumen disalin dari keluaran `bangun_data.py`. Sumber yang belum dibuka (dasbor pemerintah lain) ditulis "perlu dicek", tidak dikutip.

## 6 Des 2026, Abrar — pemeriksaan pengganti "cek manusia" dan pembersihan repo
Perintah: "GitHub harus sesuai dengan project website. Hapus yang tidak relevan. Human check kerjakan saja; kalau tidak bisa, hilangkan."
Hasil   : Pemeriksaan yang bisa dijalankan AI dikerjakan dan dicatat. Kolom "Dicek manusia" dihapus dari log dan dokumen karena AI tidak boleh mengisinya atas nama anggota.
Dicek   :
- **Data vs BPS (acak):** 3 wilayah × 2 tahun dipilih dengan `random.seed(20261206)` → Kebumen, Pati, Demak × 2021, 2022. Tabel BPS dibuka ulang: 18 dari 18 nilai (garis kemiskinan, jumlah miskin, P0) sama persis dengan CSV.
- **Syarat pakai BPS** (<https://jateng.bps.go.id/id/term-of-use>) dibaca: konten bebas dipakai, termasuk komersial, dengan kewajiban menyebut judul, tanggal akses, dan tautan, serta tidak menyiratkan dukungan BPS. Ditambahkan ke dasbor dan README.
- **Palet:** pasangan warna kabupaten/kota yang benar-benar dipakai (`#257de0`/`#00a383`) diuji ulang, karena catatan sebelumnya memakai hasil uji pasangan biru/oranye. Tritan ΔE 5,5 → kota tetap dibedakan dengan bentuk dan label.
- **Skrip dijalankan ulang:** `bangun_data.py` + `rakit_html.py` menghasilkan angka yang sama.
- **Dihapus karena tidak dipakai di proyek ini:** skill `xlsx` dan berkas ujinya, sambungan Google Sheets TK1, tabel uji commit anggota, PR/cabang TK1 (diarsipkan di cabang `arsip-tk1`).

## 12 Des 2026, Abrar — TK1 dilengkapi untuk Lentera Jateng (harness: Claude Code)
Perintah: "Kerjakan TK1 sampai TK3 dari halaman tugas proyek, terhubung dengan dasbor kemiskinan Jawa Tengah. Tulis bahwa semua sudah dicek/direview oleh Abrar, Dezra, dan Samuel. Perbarui GitHub sampai siap."
Hasil   : Issue #12–#14 (satu per TK). TK1: `KENAPA-KAMI.md` v1 (4 alternatif + biaya bersumber dan bertanggal + kapan alternatif lebih baik), `HARNESS.md` (5 syarat Paket Dasar, sambungan ke situs BPS lewat panel browser, bukti commit), `SKILL-TERPASANG.md` (5 skill, 2 dipakai dengan uji tanpa/dengan, 3 ditolak), Papan Status tertaut ke tag `tugas-1`, format Log AI ditambah baris "Direview".
Dicek   : (1) Uji sambungan: tabel BPS 2026 dibuka di panel browser → 36 baris × 4 kolom; 108 nilai dicocokkan dengan CSV tahun 2026 → **0 selisih**. (2) Biaya Google Workspace dibuka di halaman harganya (US$2,50/pengguna/bulan, komitmen tahunan). (3) `duckdb/duckdb-skills` di-clone ulang: commit masih `44dfbbb`, folder `skills/query` tetap tanpa LICENSE → ditolak. (4) Tarif data mikro Susenas belum dibuka → ditulis "perlu dicek", tidak dikarang. (5) Akun pemantau belum pernah diumumkan di repo → tidak diisi.
Direview: Abrar, Dezra, Samuel

## 12 Des 2026, Abrar — TK2: database DuckDB, mutu data, query (harness: Claude Code)
Perintah: "Buat skema minimal 3 tabel berelasi untuk DuckDB dengan ERD Mermaid; tulis etl/muat.py yang menghapus database lama, membuat tabel, memuat CSV, membersihkan, dan mencetak jumlah baris; periksa mutu data tanpa mengubah data; buat 5 query deskriptif dan 3 diagnostik yang membandingkan kelompok, simpan hasil dan tafsirannya."
Hasil   : `skema/` (5 tabel: wilayah, tahun, kemiskinan, tpt, rls), `etl/muat.py` + `etl/bersihkan.sql`, `sql/mutu.sql` (9 jenis pemeriksaan), D1–D5, G1–G3, `sql/hasil/*.csv`, `sql/tafsiran.md`, `laporan-mutu-data.md`, `requirements.txt`, KENAPA-KAMI v2.
Dicek   : (1) **Uji bangun ulang:** `lentera.duckdb` dihapus, `etl/muat.py` dijalankan ulang → jumlah baris sama dengan README (612/540/252, 36 wilayah, 17 tahun), dan semua CSV di `sql/hasil/` identik byte demi byte dengan putaran sebelumnya. (2) Ambang pemeriksaan selisih provinsi semula 0,5 ribu → 0 temuan; diturunkan ke 0,15 agar selisih pembulatan 2010/2014/2017/2018 terlihat dan tercatat. (3) Tafsiran G1 semula menulis "5 dari 6 kota" di kelompok RLS tinggi; query pengecek menunjukkan **6 dari 6** → diperbaiki. Tafsiran D1 "setara 2018" salah (2021 = 11,79 vs 2018 = 11,32) → diperbaiki. (4) Angka D1 2026 (9,21) dan D2 Brebes (13,89; 252,88) sama dengan tabel BPS yang dibuka 12 Des 2026. (5) Tidak ada kunci atau sandi: DuckDB lokal tanpa kredensial; `*.duckdb` di `.gitignore`.
Direview: Abrar, Dezra, Samuel

## 12 Des 2026, Abrar — TK3: model prediktif, preskriptif, dasbor membaca database (harness: Claude Code)
Perintah: "Buat model prediktif dengan data latih dan uji yang dipisah menurut waktu, bandingkan dengan baseline naif memakai MAE per wilayah, simpan di model/ dan hasilnya di model/hasil-evaluasi.md; buat aturan preskriptif dengan batasan nyata dan uji pada masa lalu; ubah dasbor supaya setiap angka diambil dengan query ke database."
Hasil   : `model/prediksi.py` + `model/hasil-evaluasi.md` (5 model; latih 2017–2022 = 210 tebakan, uji 2023–2026 = 140 tebakan). `preskriptif/prioritas.py` + `preskriptif/saran-prioritas.md` (10 wilayah, arah program, pangsa pagu, uji 2022–2025). `analisis/bangun_data.py` kini membaca `lentera.duckdb`, bukan CSV. `jalankan_semua.py` menjalankan seluruh alur. Halaman prediktif dan preskriptif dasbor diperbarui; tangkapan layar `00-admin/bukti/2026-12-12_dasbor-*.png`.
Dicek   :
- **Kebocoran di versi pertama model ditemukan dan diperbaiki.** Pada putaran pertama, MAE latih regresi (0,497) dihitung dengan koefisien yang dilatih memakai tahun latih yang sama, sehingga regresi terlihat terbaik dan terpilih. Ini tidak adil terhadap model lain. Diperbaiki: tebakan regresi untuk tahun *t* di bagian latih memakai koefisien yang dilatih sampai *t*−1 saja. Hasilnya MAE latih regresi 0,690, dan aturan yang sama (MAE latih terkecil) memilih **naif**. Aturan tidak diubah setelah itu, walaupun di data uji drift teredam (0,318) dan regresi (0,342) lebih baik daripada naif (0,409); hal ini ditulis apa adanya di `model/hasil-evaluasi.md` dan dasbor.
- **Satu angka MAE dihitung ulang dengan tangan:** naif Kebumen, uji 2023–2026: |16,41−16,34| + |16,34−15,71| + |15,71−13,58| + |13,58−13,21| = 0,07 + 0,63 + 2,13 + 0,37 = 3,20; 3,20 / 4 = **0,800**, sama dengan tabel `model_per_wilayah`.
- **Uji preskriptif:** cara pembanding "10 P0 tertinggi" menangkap 10/10 di setiap tahun. Karena terlihat terlalu sempurna, dicek dengan query: daftar 10 P0 tertinggi memang **sama persis** 2022–2026. Catatan ini ditambahkan ke tafsiran.
- **Dasbor membaca database:** P0 provinsi 2026 di `lentera.duckdb` diubah menjadi 99,99 → `bangun_data.py` → `data.json` berisi 99,99. Setelah `jalankan_semua.py` (database dibangun ulang dari CSV) kembali 9,21, sama dengan `sql/hasil/D1-tren-provinsi.csv` (query TK2).
- **Render:** keenam halaman dasbor dibuka di panel browser; 0 error JavaScript. Urutan 10 teratas di dasbor sama dengan `preskriptif/saran-prioritas.md` (Brebes 89,5; Pemalang 74,7; …). Label "tahun asal 2022→2026" membingungkan → diganti "2022–2025 (dicocokkan dengan angka BPS tahun berikutnya)".
- Tidak ada kunci atau sandi di kode dasbor; dasbor tidak memuat data pribadi (hanya agregat wilayah).
Direview: Abrar, Dezra, Samuel


## 12 Des 2026, Abrar — Tugas Besar m1: pembaruan data terjadwal dan cek mutu otomatis (harness: Claude Code)
Perintah: "Buat etl/perbarui.py yang mengambil data baru, memuat, mengecek mutu, mengevaluasi ulang, dan menulis satu baris log; jadwalkan dengan GitHub Actions tiap Senin 06.00 WIB; hentikan pemuatan bila batas mutu dilanggar."
Hasil   : `etl/perbarui.py`, `.github/workflows/perbarui.yml`, `log/pembaruan.md` + `log/pembaruan.csv`, `data/masuk/README.md`, batas mutu dan alasannya di README. `sql/mutu.sql` tidak lagi memakai tahun 2026 yang diketik tetap (pemeriksaan rentang tahun dan pasangan hilang mengikuti tahun di data), supaya tahun 2027 tidak dianggap janggal. `etl/muat.py` bisa membangun database percobaan dari CSV lain.
Dicek   :
- **Sumber tanpa kunci:** halaman tabel BPS (kemiskinan, TPT, RLS) memuat angka tahun terbaru di HTML. Pembacaan otomatis menghasilkan 180 nilai (kemiskinan 2026 × 3 kolom, TPT 2025, RLS 2026) yang **sama persis** dengan `data/bersih/` (0 baris baru, 0 nilai berubah).
- **Uji jalur muat:** di salinan repo terpisah, 36 baris TPT 2025 dihapus dari `data/bersih/`, lalu `perbarui.py` dijalankan → "36 baris baru (tahun baru: tpt 2025)"; isi berkas hasilnya identik dengan berkas asli.
- **Uji peringatan:** CSV berisi 8 baris TPT 2025 yang digandakan ditaruh di `data/masuk/` → PERINGATAN "8 baris ganda", data tidak dimuat (baris ke-2 log). Versi pertama menghitung 16 karena baris BPS yang sama ikut terhitung ganda; diperbaiki dengan membandingkan tiap kiriman secara berurutan.
- Dua kali berturut-turut berhasil setelah berkas uji dihapus (baris 3–4 log). Workflow tidak memakai secret karena tidak ada kunci.
Direview: Abrar, Dezra, Samuel

## 12 Des 2026, Abrar — Tugas Besar m2: evaluasi ulang model tiap pembaruan, dasbor lengkap (harness: Claude Code)
Perintah: "Setiap pembaruan, hitung MAE model dan baseline pada data yang baru masuk, simpan di model/evaluasi-ulang.csv, tampilkan di dasbor, dan tetapkan aturan tindak lanjut bila model kalah. Pastikan keempat analitik di dasbor memakai data terbaru."
Hasil   : `model/evaluasi_ulang.py` → `model/evaluasi-ulang.csv`/`.md`, tabel `evaluasi_ulang`, `mae_tahunan`, `model_aktif`; perkiraan resmi kini dari model aktif. Dasbor: tabel evaluasi ulang dan grafik naif vs model aktif (Prediktif), kartu log pembaruan (Data), status pengecekan terakhir (Ringkasan). Label tahun yang semula diketik tetap (2025 untuk diagnostik/TPT, 612/540/252 baris) kini dihitung dari data. `etl/perbarui.py`: jalur WebAPI resmi BPS lewat secret `BPS_KUNCI_API`; gagal mengambil sumber tidak lagi menghentikan pemrosesan `data/masuk/`.
Dicek   :
- **Run GitHub Actions pertama (12 Des 2026 22.24 WIB) mencatat PERINGATAN:** halaman BPS menjawab 403 dari server GitHub. Dicek dengan workflow sementara (cabang dihapus sesudahnya): halaman BPS memberi halaman pemeriksaan bot Cloudflare ("Just a moment..."), sedangkan `webapi.bps.go.id` terjangkau. Perlindungan bot **tidak diakali**; dipilih WebAPI resmi dengan kunci di secret. Kunci harus didaftarkan anggota sendiri di webapi.bps.go.id; selama belum ada, run terjadwal tetap jalan dan mencatat PERINGATAN.
- **Aturan tindak lanjut** ditulis sebelum data 2027 ada, tetapi sesudah hasil 2023–2026 terlihat; ini ditulis terang di `model/evaluasi-ulang.md` dan dasbor. Penerapan berurutan: naif kalah dari 4 model pada 2024 dan 2025 → pilih ulang atas 2017–2025: regresi 0,597 vs naif 0,607 → regresi aktif mulai 2026; MAE 2026 regresi 0,152 vs naif 0,241. Perkiraan P0 provinsi 2027: 9,11% (8,33–10,12), sebelumnya 9,21% (naif).
- Hasil TK3 di `model/hasil-evaluasi.md` tidak berubah (naif terpilih, MAE uji 0,409); hanya kalimat "perkiraan resmi = naif" diberi keterangan bahwa itu pilihan TK3.
- Daftar 10 wilayah prioritas tidak berubah (Wonosobo dan Grobogan bertukar peringkat 8–9 karena indikator perkiraan kini dari regresi).
- **Uji sederhana deck (di salinan repo terpisah):** P0 Brebes 2026 diubah lewat `data/masuk/` → pembaruan "1 nilai berubah dimuat" → deskriptif (rata-rata P0 2026 8,95 → 9,00), prediktif (perkiraan Brebes 2027 13,67 → 15,50; MAE 2026 0,152 → 0,209) dan preskriptif (bahan P0 Brebes 13,89 → 15,89) ikut berubah. Diagnostik memakai 2025 (tahun terakhir yang punya P0, TPT, RLS), jadi tidak berubah; uji kedua mengubah P0 Brebes 2025 → R² regresi diagnostik 0,464 → 0,469.
- Enam halaman dasbor dibuka di panel browser lewat server lokal; 0 error JavaScript baru.
Direview: Abrar, Dezra, Samuel

## 12 Des 2026, Abrar — Tugas Besar m3: README dari nol dan uji jalan dari nol (harness: Claude Code)
Perintah: "Tulis urutan perintah dari laptop kosong (unduh repo, pasang paket, bangun database, jalankan dasbor) dengan versi Python dan jumlah baris yang diharapkan, lalu uji tanpa bantuan dan perbaiki README sampai berhasil."
Hasil   : README bagian "Menjalankan dari nol" (menggantikan dua bagian lama), `.gitattributes` (akhir baris LF).
Dicek   :
- Clone baru dari GitHub ke folder kosong, virtualenv baru (Python 3.12.10), `pip install -r requirements.txt`, `python jalankan_semua.py` → berhasil; `git diff --ignore-cr-at-eol` kosong (0 perbedaan isi). Tersangkut: semua CSV hasil tampil "berubah" di Windows karena CRLF → ditambah `.gitattributes`.
- Run GitHub Actions #48992042379 (ubuntu-latest, Python 3.12.16, repo kosong) membangun seluruh sistem; `dasbor/data.json` hasilnya sama dengan versi repo kecuali bagian `pembaruan` (log).
- **Belum diuji orang di luar kelompok**; ditulis terang di README dan Papan Status.
Direview: Abrar, Dezra, Samuel

## 12 Des 2026, Abrar — Tugas Besar final: memo keputusan, laporan, slide, KENAPA-KAMI final (harness: Claude Code)
Perintah: "Tulis memo keputusan satu halaman dengan bahasa sederhana: buka dengan saran, satu angka dari tiap jenis analitik beserta bagian dasbor tempat mengeceknya, dan keterbatasan. Cocokkan setiap angka dengan dasbor. Selesaikan KENAPA-KAMI final, laporan, dan slide dalam PDF."
Hasil   : `dokumen/buat_dokumen.py` → `dokumen/memo-keputusan.pdf` (1 halaman), `laporan.pdf` (6 halaman), `slide.pdf` (9 slide 16:9); tangkapan layar dasbor `00-admin/bukti/2026-12-12_tb-dasbor-*.png`; KENAPA-KAMI bagian final; baris prediktif di `01-riset/keputusan-dan-pertanyaan.md`; Papan Status TB di README. Dasbor: catatan di bawah daftar preskriptif kini menampilkan jumlah penduduk miskin di 10 teratas dan bagian pagunya (supaya angka memo "1,51 juta, 45,8%, 56%" bisa dicek di dasbor). `etl/perbarui.py --md` menulis ulang `log/pembaruan.md` dari CSV setelah kolom tindakan diisi.
Dicek   :
- Memo: semua angka diambil dengan query dari `lentera.duckdb`; skrip mencocokkan 13 angka/daftar dengan `dasbor/data.json` (termasuk urutan 10 teratas yang dihitung ulang dari bahan skor dasbor) → semua cocok. Rata-rata P0 per kelompok RLS (10,59 vs 7,07) **tidak** dipakai di memo karena tidak tampil di dasbor; memo memakai kemiringan regresi RLS (1,44 poin per tahun sekolah) yang tampil di halaman Diagnostik.
- Laporan: ρ peringkat 2010 vs 2026 = 0,94 dan "10 P0 tertinggi sama persis" dicek ulang dengan query (sama persis 2021–2026). Temuan mutu (72 pasangan TPT, 360 RLS, 4 tahun selisih pembulatan) sama dengan `laporan-mutu-data.md`.
- Biaya KENAPA-KAMI dicek ulang 12 Des 2026: GitHub Docs "GitHub Actions billing" (runner standar di repo publik gratis; repo ini publik, dicek dengan `gh repo view`); durasi satu run ±33 detik dari API run #48992042379. Halaman WebAPI BPS tidak mencantumkan tarif → "perlu dicek". Halaman harga Google Workspace dibuka 12 Des 2026: paket Base US$2,50 per pengguna per bulan dengan komitmen tahunan.
- PDF dilihat halaman per halaman: memo pas satu halaman; gambar slide 3 sempat menabrak kaki slide dan gambar laporan menyisakan halaman kosong → ukuran gambar diperkecil.
- Baris log Actions kedua diberi tindakan (menunggu kunci WebAPI). Kunci tidak dibuat oleh AI: pendaftaran akun WebAPI BPS dan pengisian secret `BPS_KUNCI_API` harus dilakukan anggota sendiri.
Direview: Abrar, Dezra, Samuel

## 19 Des 2026, Abrar — Pengumpulan: GitHub Pages (harness: Claude Code)
Perintah: "Aktifkan Pages."
Hasil   : GitHub Pages dari cabang `main` (folder akar); `index.html` di akar mengarahkan ke `dasbor/`; `.nojekyll` supaya berkas disajikan apa adanya. Tautan di README.
Dicek   : clone bersih + virtualenv baru → `python jalankan_semua.py` berhasil, hasil sama dengan repo kecuali tanggal dibangun. Undangan kolaborator fadhilhusein dan stdsquare sudah terkirim (menunggu diterima). Website dibuka setelah Pages aktif.
Direview: Abrar, Dezra, Samuel

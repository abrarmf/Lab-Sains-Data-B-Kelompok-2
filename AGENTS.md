# AGENTS.md — Instruksi untuk AI (Lab Sains Data B, Kelompok 2)

> Dibaca harness di awal setiap sesi (Claude Code membacanya lewat `CLAUDE.md`). Untuk AI lain, tempel isi berkas ini di awal percakapan.

## Tujuan
**Lentera Jateng**: dasbor analitik kemiskinan 35 kabupaten/kota Jawa Tengah (2010–2026) untuk membantu **tim perencana penanggulangan kemiskinan daerah** menentukan, **setiap tahun setelah BPS merilis angka kemiskinan kabupaten/kota**, wilayah mana yang didahulukan dan arah program apa yang perlu ditekankan.
Empat pertanyaan analitik (deskriptif, diagnostik, prediktif, preskriptif) ada di `01-riset/keputusan-dan-pertanyaan.md`. Sumber utama: tabel BPS Provinsi Jawa Tengah.

## Aturan AI dan data
1. **Jangan mengarang** data, angka, tautan, target, atau kutipan. Setiap angka harus bisa ditelusuri ke berkas di `data/`, ke `analisis/bangun_data.py`, atau ke tautan yang sudah dibuka. Kalau belum dicek, tulis "perlu dicek".
2. **Sumber yang belum dibuka sendiri tidak boleh masuk tabel** `01-riset/sumber-data.md`. Tandai usulan yang tidak yakin masih ada.
3. **Jangan menulis kunci, token, atau sandi** ke berkas apa pun. Simpan di `.env` (sudah di `.gitignore`). Kunci yang terlanjur ter-commit dianggap bocor: cabut, buat baru, catat di `LOG-AI.md`.
4. **Data pribadi tidak masuk repo**: nama, nomor HP, email, alamat, NIK orang sungguhan. Data proyek ini adalah agregat wilayah dari BPS, jadi tidak memuat data pribadi. Data penerima bantuan (mis. DTSEN) tidak dipakai.
5. **Data mitra atau instansi** yang tidak publik tidak ditempel ke layanan AI yang memakai percakapan untuk melatih model; anonimkan dulu.
6. **Database tidak di-commit**: `lentera.duckdb` selalu dibangun ulang dengan `python etl/muat.py`. Query hanya membaca; perubahan data lewat `etl/bersihkan.sql`.
7. **Jangan mengubah isi `data/mentah/`** (tidak di-commit). Data publik BPS yang sudah dibersihkan disimpan di `data/bersih/`; setiap perubahan berkas di sana wajib dicek ulang dengan checksum per tahun terhadap tabel BPS dan dicatat di `LOG-AI.md`.
8. **Angka di dasbor dihitung oleh skrip**, bukan diketik tangan. Ubah skrip yang bersangkutan, lalu jalankan `python jalankan_semua.py`. Jangan mengedit `dasbor/index.html` atau `dasbor/data.json` langsung; ubah `dasbor/templat.html`.
9. **Klaim sebab-akibat dilarang** kecuali ada desain yang mendukungnya. Analisis diagnostik di proyek ini bersifat asosiasi tingkat wilayah.
10. **Model prediktif selalu dibandingkan dengan tebakan naif** (nilai tahun terakhir). Data dipisah menurut waktu (latih 2017–2022, uji 2023–2026); pilihan TK3 dibuat dari data latih saja dan hasil ujinya tidak diubah. Sejak Tugas Besar, model aktif hanya boleh diganti lewat aturan tindak lanjut tertulis di `model/evaluasi_ulang.py` (model lain lebih baik dua tahun berturut-turut → pilih ulang dengan MAE semua tahun), bukan dengan memilih tangan. Bila model kalah, tulis apa adanya.
11. **Skill pihak ketiga** dipakai hanya setelah diperiksa dan dicatat di `SKILL-TERPASANG.md`. Skill yang di-commit ke repo ditaruh di `.claude/skills/`.
12. **Tag Release** (`tugas-1`, `tugas-2`, …) tidak boleh dipindah atau dihapus. Jangan pernah melakukan `git push --force`.
13. Tulis dalam **bahasa Indonesia** yang singkat dan jelaskan alasannya, supaya setiap anggota bisa menjelaskan isi repo saat ditanya.

## Struktur
| Path | Isi |
|---|---|
| `README.md` | Papan Status di paling atas |
| `KENAPA-KAMI.md` | alasan sistem dibuat, alternatif, dan kapan alternatif lebih baik |
| `LOG-AI.md` | catatan pekerjaan AI: perintah, hasil, yang dicek manusia |
| `HARNESS.md`, `SKILL-TERPASANG.md` | harness, sambungan aplikasi, skill yang diperiksa |
| `00-admin/` | anggota, bukti (tangkapan layar dasbor) |
| `01-riset/` | keputusan & pertanyaan, sumber data, riset kreatif, bukti bertanggal |
| `data/bersih/` | CSV dari BPS yang sudah dibersihkan (titik desimal, satu baris per wilayah-tahun) |
| `data/peta/` | batas 35 kab/kota Jawa Tengah (GADM) dengan kode BPS |
| `data/sampel/` | potongan kecil untuk dibaca cepat |
| `data/mentah/` | salinan asli dari sumber, **tidak di-commit** |
| `kamus-data.md` | arti setiap kolom di `data/` dan tabel database |
| `skema/` | `erd.md` (Mermaid), `skema.sql` (DuckDB) |
| `etl/` | `muat.py` (bangun `lentera.duckdb` dari nol), `bersihkan.sql`, `perbarui.py` (pembaruan terjadwal: ambil, cek mutu, muat, bangun ulang, log) |
| `.github/workflows/` | `perbarui.yml` (GitHub Actions tiap Senin 06.00 WIB; kunci hanya lewat secret `BPS_KUNCI_API`) |
| `data/masuk/` | CSV baru dari anggota; dicek mutunya sebelum masuk `data/bersih/` |
| `log/` | `pembaruan.md`/`pembaruan.csv` (satu baris per pembaruan), `status-terakhir.txt` |
| `sql/` | `mutu.sql`, `deskriptif/`, `diagnostik/`, `hasil/` (CSV), `tafsiran.md`, `jalankan.py` |
| `laporan-mutu-data.md` | temuan mutu data, jumlah baris sebelum/sesudah |
| `model/` | `prediksi.py` (latih 2017–2022, uji 2023–2026, vs naif), `hasil-evaluasi.md`; `evaluasi_ulang.py` (tiap pembaruan, aturan tindak lanjut, perkiraan resmi), `evaluasi-ulang.csv`/`.md` (hasil skrip) |
| `preskriptif/` | `prioritas.py` (10 wilayah, arah program, uji aturan), `saran-prioritas.md` (hasil skrip) |
| `jalankan_semua.py` | satu perintah untuk seluruh alur |
| `analisis/` | `bangun_data.py` (query `lentera.duckdb` → `dasbor/data.json`), `rakit_html.py` |
| `dasbor/` | `templat.html` (sumber), `data.json` dan `index.html` (hasil skrip) |
| `dokumen/` | `buat_dokumen.py` (memo dari database, dicocokkan dengan `dasbor/data.json`, cetak PDF), `memo-keputusan`, `laporan`, `slide` (.html + .pdf) |

## Log AI
Setiap pekerjaan AI yang hasilnya masuk repo dicatat di `LOG-AI.md` dengan format:
```
## <tanggal>, <nama anggota>
Perintah: "<perintah penting>"
Hasil   : <berkas/angka yang dihasilkan>
Dicek   : <apa yang dicek, apa yang salah, apa yang diperbaiki>
Direview: <anggota yang mereview>
```
Di akhir sesi, AI menambahkan ringkasan dengan format yang sama. Baris "Direview" diisi sesuai keputusan ketua kelompok (Abrar) yang dicatat di `LOG-AI.md`.

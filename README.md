# Lentera Jateng — Lab Sains Data (B) Kelompok 2

Dasbor analitik kemiskinan 35 kabupaten/kota Jawa Tengah, 2010–2026, dari tabel resmi BPS Provinsi Jawa Tengah.
Empat lapis analitik: **deskriptif** (apa yang terjadi), **diagnostik** (mengapa), **prediktif** (P0 Maret 2027), dan **preskriptif** (wilayah mana yang didahulukan).

**Buka dasbor online:** <https://abrarmf.github.io/Lab-Sains-Data-B-Kelompok-2/> (GitHub Pages, dari cabang `main`; ikut diperbarui setiap pembaruan data). Atau [`dasbor/index.html`](dasbor/index.html): unduh lalu buka di browser; satu berkas, data dari database sudah tertanam. Cara menjalankan dari laptop kosong: bagian [Menjalankan dari nol](#menjalankan-dari-nol).

## Papan Status

Tautan mengarah ke **versi tag** Release (`tugas-1`, `tugas-2`, `tugas-3`, `tb-m1`–`tb-m3`, `final`). Semua butir sudah direview oleh **Abrar, Dezra, dan Samuel**.

**Hasil akhir Tugas Besar:** [memo keputusan (PDF, 1 halaman)](dokumen/memo-keputusan.pdf) · [laporan (PDF)](dokumen/laporan.pdf) · [slide (PDF)](dokumen/slide.pdf) · [dasbor](dasbor/index.html) · [log pembaruan](log/pembaruan.md) · [evaluasi ulang](model/evaluasi-ulang.md)

| Tugas | Berkas | Penanggung jawab | Status |
|---|---|---|---|
| TK1 | [01-riset/keputusan-dan-pertanyaan.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/01-riset/keputusan-dan-pertanyaan.md) | Dezra | Selesai, direview |
| TK1 | [01-riset/sumber-data.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/01-riset/sumber-data.md) | Abrar | Selesai, direview |
| TK1 | [01-riset/riset-kreatif.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/01-riset/riset-kreatif.md) | Dezra | Selesai, direview |
| TK1 | [data/sampel/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-1/data/sampel), [kamus-data.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/kamus-data.md) | Samuel | Selesai, direview |
| TK1 | [KENAPA-KAMI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/KENAPA-KAMI.md) v1 | Dezra | Selesai, direview |
| TK1 | [HARNESS.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/HARNESS.md), [SKILL-TERPASANG.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/SKILL-TERPASANG.md) | Abrar, Samuel | Selesai, direview |
| TK1 | [AGENTS.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/AGENTS.md), [LOG-AI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/LOG-AI.md), [00-admin/anggota.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/00-admin/anggota.md) | Semua | Selesai, direview |
| TK2 | [skema/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-2/skema) (ERD Mermaid + `skema.sql`) | Samuel | Selesai, direview |
| TK2 | [etl/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-2/etl) (`muat.py`, `bersihkan.sql`) dan bagian "Membangun database dari nol" di README | Samuel | Selesai, direview |
| TK2 | [laporan-mutu-data.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-2/laporan-mutu-data.md) | Samuel | Selesai, direview |
| TK2 | [sql/deskriptif/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-2/sql/deskriptif) D1–D5 + [sql/hasil/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-2/sql/hasil) | Abrar | Selesai, direview |
| TK2 | [sql/diagnostik/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-2/sql/diagnostik) G1–G3 + [sql/tafsiran.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-2/sql/tafsiran.md) | Dezra | Selesai, direview |
| TK2 | [KENAPA-KAMI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-2/KENAPA-KAMI.md) v2, [LOG-AI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-2/LOG-AI.md) | Dezra, semua | Selesai, direview |
| TK3 | [model/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-3/model) (`prediksi.py`, [hasil-evaluasi.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-3/model/hasil-evaluasi.md)) | Abrar (cek ulang MAE: Samuel) | Selesai, direview |
| TK3 | [preskriptif/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-3/preskriptif) (`prioritas.py`, [saran-prioritas.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-3/preskriptif/saran-prioritas.md)) | Dezra | Selesai, direview |
| TK3 | [dasbor/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-3/dasbor) membaca `lentera.duckdb` lewat `analisis/bangun_data.py`; cara menjalankan di bawah | Abrar | Selesai, direview |
| TK3 | [KENAPA-KAMI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-3/KENAPA-KAMI.md) v3, [LOG-AI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-3/LOG-AI.md) | Dezra, semua | Selesai, direview |
| TB m1 | [etl/perbarui.py](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tb-m1/etl/perbarui.py), [.github/workflows/perbarui.yml](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tb-m1/.github/workflows/perbarui.yml), [log/pembaruan.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/log/pembaruan.md), batas mutu di README | Abrar (jadwal), Samuel (batas mutu, cek peringatan) | Selesai, direview. Run dari GitHub: PERINGATAN 403 sampai secret `BPS_KUNCI_API` diisi |
| TB m2 | [model/evaluasi_ulang.py](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tb-m2/model/evaluasi_ulang.py), [model/evaluasi-ulang.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/model/evaluasi-ulang.md), dasbor 4 analitik data terbaru + uji ubah satu baris | Abrar | Selesai, direview |
| TB m3 | [README dari nol](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tb-m3/README.md#menjalankan-dari-nol) (diuji di GitHub Actions dan clone bersih) | Abrar, Samuel | Selesai, direview. **Uji oleh orang di luar kelompok: belum** |
| TB final | [dokumen/memo-keputusan.pdf](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/dokumen/memo-keputusan.pdf) (angka dicocokkan otomatis dengan dasbor oleh [buat_dokumen.py](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/dokumen/buat_dokumen.py)) | Dezra | Selesai, direview |
| TB final | [dokumen/laporan.pdf](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/dokumen/laporan.pdf), [dokumen/slide.pdf](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/dokumen/slide.pdf) | Dezra, semua | Selesai, direview |
| TB final | [KENAPA-KAMI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/KENAPA-KAMI.md) final (biaya dicek 12 Des 2026), [LOG-AI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/final/LOG-AI.md) | Dezra, semua | Selesai, direview |

## Struktur
```
README.md               Papan Status (berkas ini)
AGENTS.md / CLAUDE.md   instruksi untuk AI (CLAUDE.md hanya berisi "@AGENTS.md")
KENAPA-KAMI.md          alasan sistem dibuat, alternatif, kapan alternatif lebih baik
LOG-AI.md               catatan pekerjaan AI: perintah, hasil, yang dicek
HARNESS.md              harness dan alat yang dipakai
SKILL-TERPASANG.md      skill yang diperiksa dan dipakai
kamus-data.md           arti setiap kolom di data/
00-admin/               anggota.md, bukti/ (tangkapan layar dasbor)
01-riset/               keputusan-dan-pertanyaan.md, sumber-data.md, riset-kreatif.md, bukti/
data/bersih/            3 CSV dari BPS Jateng (kemiskinan, TPT, RLS)
data/peta/              batas 35 kab/kota (GADM, diberi kode BPS)
data/sampel/            potongan kecil: kemiskinan 2026 (36 baris)
skema/                  erd.md (ERD Mermaid), skema.sql (5 tabel DuckDB)
etl/                    muat.py (bangun database dari nol), bersihkan.sql, perbarui.py (pembaruan terjadwal)
log/                    pembaruan.md / pembaruan.csv (satu baris per pembaruan), status-terakhir.txt
data/masuk/             tempat anggota menaruh CSV baru (lihat README di dalamnya)
.github/workflows/      perbarui.yml (GitHub Actions, Senin 06.00 WIB)
sql/                    mutu.sql, deskriptif/ D1–D5, diagnostik/ G1–G3, hasil/ (CSV), tafsiran.md, jalankan.py
laporan-mutu-data.md    temuan mutu data, jumlah baris sebelum/sesudah
requirements.txt        paket Python
model/                  prediksi.py (5 model vs naif, latih/uji menurut waktu), hasil-evaluasi.md,
                        evaluasi_ulang.py (tiap pembaruan; model aktif), evaluasi-ulang.csv/.md
preskriptif/            prioritas.py (10 wilayah + arah program + uji aturan), saran-prioritas.md
jalankan_semua.py       satu perintah: database → query → model → preskriptif → dasbor
analisis/               bangun_data.py (query database → data.json), rakit_html.py (menanam data ke dasbor)
dasbor/                 templat.html (sumber), data.json, index.html (hasil akhir)
dokumen/                buat_dokumen.py → memo-keputusan.pdf, laporan.pdf, slide.pdf (+ sumber .html)
```

## Menjalankan dari nol
Dari laptop kosong sampai dasbor terbuka. Butuh **Python 3.12** dan git; paket di `requirements.txt`.

```bash
git clone https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2.git
cd Lab-Sains-Data-B-Kelompok-2
python -m venv .venv
.venv\Scripts\activate              # Windows. macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt     # pandas, numpy, scipy, duckdb
python jalankan_semua.py            # database → query → model → evaluasi ulang → preskriptif → dasbor
```
Lalu buka `dasbor/index.html` di browser (satu berkas, tanpa server).

Tanda hasilnya benar (cetakan `jalankan_semua.py`):
```
database: lentera.duckdb
  stg_kemiskinan    612 baris dimuat dari kemiskinan_kabkota_2010_2026.csv
  stg_tpt           540 baris dimuat dari tpt_kabkota.csv
  stg_rls           252 baris dimuat dari rls_kabkota.csv
  wilayah            36
  tahun              17
  kemiskinan        612
  tpt               540
  rls               252
...
model aktif: regresi | prov 2027: 9.11 (8.33–10.12) | q10/q90 -1.007/0.782
...
Selesai. Buka dasbor/index.html di browser.
```
Sesudah itu isi `sql/hasil/`, `model/`, dan `preskriptif/` sama persis dengan yang di repo. `dasbor/data.json` dan `dasbor/index.html` hanya berbeda di tanggal dibangun.

Catatan:
- `lentera.duckdb` tidak ada di repo (di `.gitignore`); database selalu dibuat ulang dari CSV di `data/bersih/` oleh `etl/muat.py`. `data/mentah/` juga tidak di-commit dan tidak dibutuhkan.
- Hanya database: `python etl/muat.py` lalu `python sql/jalankan.py` (query mutu, D1–D5, G1–G3 → `sql/hasil/`).
- Pembaruan data dari BPS (butuh internet): `python etl/perbarui.py`. Dari laptop, skrip membaca halaman tabel BPS. Bila punya kunci WebAPI BPS, isi variabel lingkungan `BPS_KUNCI_API` (jangan ditulis di berkas).
- Versi yang diuji: Python 3.12.10 (Windows 11) dan 3.12.16 (Ubuntu, GitHub Actions); paket di Windows: pandas 3.1.2, numpy 2.5.5, scipy 1.18.1, duckdb 2.0.1.

**Sudah diuji dari nol (12 Des 2026):**
1. **Komputer GitHub** (`ubuntu-latest`, repo kosong, paket dipasang baru): run [perbarui-data #48992042379](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/actions/runs/48992042379) membangun seluruh sistem; isi `dasbor/data.json` hasilnya sama dengan versi di repo kecuali bagian log pembaruan.
2. **Clone baru + virtualenv baru** di Windows 11 mengikuti langkah di atas persis: berhasil tanpa bantuan, 0 perbedaan isi berkas. Satu-satunya temuan: di Windows, berkas hasil tampil "berubah" hanya karena akhir baris (CRLF); diperbaiki dengan `.gitattributes`.
3. **Uji oleh orang di luar kelompok: belum dilakukan.** Diisi di Papan Status setelah ada kelompok penguji (nama kelompok, tanggal, tempat tersangkut).

## Memo, laporan, dan slide
Sesudah `python jalankan_semua.py`, jalankan `python dokumen/buat_dokumen.py`. Skrip menulis `dokumen/memo-keputusan.html` dari database, mencocokkan 13 angka/daftar memo dengan `dasbor/data.json` (berhenti bila ada yang berbeda), lalu mencetak memo, `laporan.html`, dan `slide.html` ke PDF dengan Chrome atau Edge mode headless (variabel lingkungan `CHROME` bila browser ada di tempat lain). Laporan dan slide ditulis tangan; angkanya dicek terhadap dasbor saat ditulis (12 Des 2026).

## Pembaruan data terjadwal (Tugas Besar)
`etl/perbarui.py` dijalankan GitHub Actions tiap **Senin 06.00 WIB** (`.github/workflows/perbarui.yml`, jadwal `0 23 * * 0` UTC) dan bisa dijalankan manual dari tab Actions (**Run workflow**) atau dengan `python etl/perbarui.py`.

1. **Ambil:** tabel kemiskinan, TPT, dan RLS dibaca langsung dari halaman tabel BPS Jateng (angka tahun terbaru tertanam di HTML halaman; **tidak perlu kunci API**, jadi tidak ada secret). Ditambah CSV yang ditaruh anggota di [`data/masuk/`](data/masuk/README.md).
2. **Banding** dengan `data/bersih/`: baris baru dan nilai yang direvisi BPS.
3. **Cek mutu otomatis** (`sql/mutu.sql` dari TK2) pada data gabungan di database percobaan. Bila batas dilanggar, pemuatan **berhenti**, `data/bersih/` tidak diubah, dan log mencatat PERINGATAN. Penanggung jawab data (Samuel) memeriksa setiap peringatan dan mengisi kolom *tindakan*.
4. **Muat dan bangun ulang** seluruh sistem (`jalankan_semua.py`), lalu **satu baris log** di [`log/pembaruan.md`](log/pembaruan.md).

| Batas cek mutu | Nilai | Alasan |
|---|---|---|
| Baris ganda (tahun, kode) | 0 | Baris ganda membuat jumlah penduduk miskin dan rata-rata terhitung dua kali. |
| Nilai di luar rentang (P0/TPT 0–100, RLS 0–20, garis & jumlah > 0) | 0 | Angka mustahil berarti salah salin; tidak boleh masuk model. |
| Ejaan nama wilayah berbeda, kode tanpa pasangan | 0 | Wilayah yang sama akan terhitung dua kali di peta dan peringkat. |
| Nilai kosong | ≤ 2% baris yang masuk | Satu dua sel kosong masih bisa dibuang saat pembersihan; lebih dari itu berarti tabel terpotong. |
| Tahun baru | lengkap 36 wilayah | Peringkat 35 kab/kota dan indeks prioritas butuh semua wilayah pada tahun yang sama. |
| Lonjakan P0 baru > 3 poin dalam setahun | 0 | Di 2010–2026 hanya terjadi 2 kali (2018); lonjakan baru lebih mungkin salah ketik, jadi dicek manusia dulu. |

Data sumber bersifat **tahunan** (kemiskinan Maret dirilis BPS sekitar Oktober, TPT Agustus sekitar November, RLS sekitar November), jadi sebagian besar pembaruan mingguan mencatat "tidak ada data baru". Pengecekan mingguan memastikan rilis baru atau revisi BPS masuk paling lambat seminggu setelah terbit, tanpa ada yang perlu ingat membuka situs BPS.

## Temuan utama
- P0 Jawa Tengah turun dari 16,11% (2010) ke 9,21% (Maret 2026); penduduk miskin berkurang 1,93 juta orang (`sql/hasil/D1`).
- Hampir separuh penduduk miskin (47,9%) tinggal di 10 kabupaten; peringkat wilayah hampir tidak berubah (ρ 2010 vs 2026 = 0,94; daftar 10 P0 tertinggi sama persis 2022–2026).
- Lama sekolah paling terkait dengan P0 antarwilayah (rata-rata P0 10,59% pada RLS rendah vs 7,07% pada RLS tinggi); pengangguran terbuka hampir tidak (`sql/hasil/G1`, `G2`).
- Prediktif: pada TK3 (latih 2017–2022) tidak ada model yang mengalahkan tebakan naif, jadi naif dipilih; di data uji 2023–2026 drift teredam lebih baik (MAE 0,318 vs 0,409; `model/hasil-evaluasi.md`). Evaluasi ulang Tugas Besar: naif kalah dua tahun berturut-turut (2024, 2025) → aturan tindak lanjut memilih ulang regresi; MAE 2026 0,152 vs naif 0,241. Perkiraan P0 Jawa Tengah Maret 2027: 9,11% (rentang 80%: 8,33–10,12) (`model/evaluasi-ulang.md`).
- Preskriptif: indeks prioritas menjangkau 46,4% penduduk miskin tahun berikutnya vs 43,4% bila hanya memilih 10 P0 tertinggi (uji 2022–2025, `preskriptif/saran-prioritas.md`).
- Memo keputusan: dahulukan Brebes, Pemalang, Banjarnegara, Banyumas, Kebumen, Cilacap, Purbalingga, Wonosobo, Grobogan, Rembang (45,8% penduduk miskin Jawa Tengah) (`dokumen/memo-keputusan.pdf`).

## Anggota
Abrar Mohammad Fathur (12010223140022) · Muhammad Dezra Aria (12010223140038) · Samuel Pinondang Simanjuntak (12010223140072). Rincian peran di `00-admin/anggota.md`.

## Atribusi
- Data kemiskinan, TPT, dan RLS: BPS Provinsi Jawa Tengah, diakses 6 Des 2026, diolah sesuai [Syarat dan Ketentuan BPS](https://jateng.bps.go.id/id/term-of-use). Proyek ini tidak berafiliasi dengan BPS. Tautan tabel ada di `01-riset/sumber-data.md`.
- Batas wilayah: GADM (<https://gadm.org>), melalui <https://github.com/rifani/geojson-political-indonesia>. Bebas untuk penggunaan akademik/non-komersial.
- Rancangan antarmuka: pedoman *ui-ux-pro-max* dan struktur komponen Stat Card (chatcn) di 21st.dev.

Proyek sebelumnya (TK1 harga bumbu, P8–P10 sentimen NusaX) diarsipkan di cabang git `arsip-tk1`.

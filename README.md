# Lentera Jateng — Lab Sains Data (B) Kelompok 2

Dasbor analitik kemiskinan 35 kabupaten/kota Jawa Tengah, 2010–2026, dari tabel resmi BPS Provinsi Jawa Tengah.
Empat lapis analitik: **deskriptif** (apa yang terjadi), **diagnostik** (mengapa), **prediktif** (P0 Maret 2027), dan **preskriptif** (wilayah mana yang didahulukan).

**Buka dasbor:** [`dasbor/index.html`](dasbor/index.html). Unduh lalu buka di browser; satu berkas, data sudah tertanam.

## Papan Status

Tautan mengarah ke **versi tag** Release (`tugas-1`, `tugas-2`, `tugas-3`). Semua butir sudah direview oleh **Abrar, Dezra, dan Samuel**.

| Tugas | Berkas | Penanggung jawab | Status |
|---|---|---|---|
| TK1 | [01-riset/keputusan-dan-pertanyaan.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/01-riset/keputusan-dan-pertanyaan.md) | Dezra | Selesai, direview |
| TK1 | [01-riset/sumber-data.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/01-riset/sumber-data.md) | Abrar | Selesai, direview |
| TK1 | [01-riset/riset-kreatif.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/01-riset/riset-kreatif.md) | Dezra | Selesai, direview |
| TK1 | [data/sampel/](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/tree/tugas-1/data/sampel), [kamus-data.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/kamus-data.md) | Samuel | Selesai, direview |
| TK1 | [KENAPA-KAMI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/KENAPA-KAMI.md) v1 | Dezra | Selesai, direview |
| TK1 | [HARNESS.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/HARNESS.md), [SKILL-TERPASANG.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/SKILL-TERPASANG.md) | Abrar, Samuel | Selesai, direview |
| TK1 | [AGENTS.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/AGENTS.md), [LOG-AI.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/LOG-AI.md), [00-admin/anggota.md](https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/blob/tugas-1/00-admin/anggota.md) | Semua | Selesai, direview |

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
analisis/               bangun_data.py (4 lapis analitik), rakit_html.py (menanam data ke dasbor)
dasbor/                 templat.html (sumber), data.json, index.html (hasil akhir)
```

## Mengulang analisis
```bash
python3 analisis/bangun_data.py   # baca data/bersih/*.csv, tulis dasbor/data.json
python3 analisis/rakit_html.py    # tanam data.json + CSV ke dasbor/index.html
```
Butuh Python 3 dengan `pandas`, `numpy`, `scipy`.

## Temuan utama
- P0 Jawa Tengah turun dari 16,11% (2010) ke 9,21% (Maret 2026); penduduk miskin berkurang 1,93 juta orang.
- Peringkat wilayah hampir tidak berubah: korelasi peringkat P0 2010 vs 2026 ρ = 0,94. Brebes tertinggi pada 2026 (13,89%).
- Rata-rata lama sekolah paling terkait dengan P0 antarwilayah (r = −0,68, n = 35); pengangguran terbuka tidak (r = 0,16, p = 0,36).
- Model terbaik (drift teredam) hanya 3,2% lebih akurat daripada tebakan naif pada backtest 350 tebakan (MAE 0,553 vs 0,571 poin).

## Anggota
Abrar Mohammad Fathur (12010223140022) · Muhammad Dezra Aria (12010223140038) · Samuel Pinondang Simanjuntak (12010223140072). Rincian peran di `00-admin/anggota.md`.

## Atribusi
- Data kemiskinan, TPT, dan RLS: BPS Provinsi Jawa Tengah, diakses 6 Des 2026, diolah sesuai [Syarat dan Ketentuan BPS](https://jateng.bps.go.id/id/term-of-use). Proyek ini tidak berafiliasi dengan BPS. Tautan tabel ada di `01-riset/sumber-data.md`.
- Batas wilayah: GADM (<https://gadm.org>), melalui <https://github.com/rifani/geojson-political-indonesia>. Bebas untuk penggunaan akademik/non-komersial.
- Rancangan antarmuka: pedoman *ui-ux-pro-max* dan struktur komponen Stat Card (chatcn) di 21st.dev.

Proyek sebelumnya (TK1 harga bumbu, P8–P10 sentimen NusaX) diarsipkan di cabang git `arsip-tk1`.

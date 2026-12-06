# Lentera Jateng — Lab Sains Data (B) Kelompok 2

Dasbor analitik kemiskinan 35 kabupaten/kota Jawa Tengah, 2010–2026, dari tabel resmi BPS Provinsi Jawa Tengah.
Empat lapis analitik: **deskriptif** (apa yang terjadi), **diagnostik** (mengapa), **prediktif** (P0 Maret 2027), dan **preskriptif** (wilayah mana yang didahulukan).

**Buka dasbor:** [`dasbor/index.html`](dasbor/index.html). Unduh lalu buka di browser; satu berkas, data sudah tertanam.

## Papan Status

| Bagian | Berkas | Penanggung jawab | Status | Cara dicek |
|---|---|---|---|---|
| Keputusan & 4 pertanyaan | [01-riset/keputusan-dan-pertanyaan.md](01-riset/keputusan-dan-pertanyaan.md) | Dezra | Selesai | Angka di tabel disalin dari keluaran `bangun_data.py` |
| Sumber data | [01-riset/sumber-data.md](01-riset/sumber-data.md) | Abrar | Selesai | 5 tautan dibuka; syarat pakai BPS dibaca |
| Riset kreatif | [01-riset/riset-kreatif.md](01-riset/riset-kreatif.md) | Dezra | Selesai | Hanya alat yang sudah dibuka |
| Data bersih + kamus | [data/bersih/](data/bersih/), [kamus-data.md](kamus-data.md) | Samuel | Selesai | Checksum per tahun 0 selisih; 18 nilai acak dicocokkan ulang dengan BPS |
| Analisis 4 lapis | [analisis/bangun_data.py](analisis/bangun_data.py) | Abrar | Selesai | Dijalankan ulang; perkiraan provinsi dihitung ulang dengan tangan |
| Dasbor | [dasbor/](dasbor/) | Abrar | Selesai | Dirender di 1366 px dan 390 px, semua halaman, tanpa error |
| Alasan proyek | [KENAPA-KAMI.md](KENAPA-KAMI.md) | Dezra | Selesai | – |
| Harness & skill | [HARNESS.md](HARNESS.md), [SKILL-TERPASANG.md](SKILL-TERPASANG.md) | Abrar, Samuel | Selesai | Skill diperiksa sebelum dipakai |
| Log AI | [LOG-AI.md](LOG-AI.md) | Semua | Selesai | – |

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

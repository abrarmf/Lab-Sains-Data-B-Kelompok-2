# Lentera Jateng — Lab Sains Data (B) Kelompok 2

Dasbor analitik kemiskinan 35 kabupaten/kota Jawa Tengah, 2010–2026, dari tabel resmi BPS.
Empat lapis analitik: **deskriptif** (apa yang terjadi), **diagnostik** (mengapa), **prediktif** (P0 Maret 2027), dan **preskriptif** (wilayah mana yang didahulukan).

**Buka dasbor:** unduh `dasbor/index.html` lalu buka di browser (satu berkas, data sudah tertanam). Versi daring ada di artifact Claude milik Abrar (tautan dibagikan di grup).

## Papan Status

| Bagian | Berkas | Penanggung jawab | Status |
|---|---|---|---|
| Keputusan & 4 pertanyaan | [01-riset/keputusan-dan-pertanyaan.md](01-riset/keputusan-dan-pertanyaan.md) | Dezra | Draf AI, menunggu review |
| Sumber data | [01-riset/sumber-data.md](01-riset/sumber-data.md) | Abrar | Draf AI, menunggu cek ulang tautan |
| Riset kreatif | [01-riset/riset-kreatif.md](01-riset/riset-kreatif.md) | Dezra | Draf AI, menunggu review |
| Data bersih + kamus | [data/bersih/](data/bersih/), [kamus-data.md](kamus-data.md) | Samuel | Selesai (checksum 0 selisih), menunggu cek manusia |
| Analisis 4 lapis | [analisis/bangun_data.py](analisis/bangun_data.py) | Abrar | Selesai, menunggu cek manusia |
| Dasbor | [dasbor/index.html](dasbor/index.html) | Abrar | Selesai, menunggu uji di HP & laptop anggota |
| Alasan proyek | [KENAPA-KAMI.md](KENAPA-KAMI.md) v2 | Dezra | Draf AI, menunggu review |
| Harness & skill | [HARNESS.md](HARNESS.md), [SKILL-TERPASANG.md](SKILL-TERPASANG.md) | Semua | Diperbarui; bagian Dezra/Samuel masih kosong |
| Log AI | [LOG-AI.md](LOG-AI.md) | Semua | Baris "Dicek manusia" belum diisi |

**Riwayat:** isi Tugas Kecil 1 (proyek harga bumbu PIHPS) dan arsip P8–P10 (sentimen NusaX) tidak dihapus dari sejarah git. Keduanya bisa dilihat di commit sebelum restrukturisasi dan, setelah Release terbit, di tag `tugas-1`.

## Struktur
```
README.md               Papan Status (berkas ini)
AGENTS.md / CLAUDE.md   instruksi untuk AI (CLAUDE.md hanya berisi "@AGENTS.md")
KENAPA-KAMI.md          alasan sistem dibuat, alternatif, kapan alternatif lebih baik
LOG-AI.md               catatan pekerjaan AI: perintah, hasil, yang dicek manusia
HARNESS.md              harness yang dipakai + sambungan aplikasi
SKILL-TERPASANG.md      skill yang diperiksa (dipasang / ditolak)
kamus-data.md           arti setiap kolom di data/
.claude/skills/xlsx/    skill yang lolos pemeriksaan (Apache-2.0)
00-admin/               anggota.md, bukti/ (uji skill, tangkapan layar dasbor)
01-riset/               keputusan-dan-pertanyaan.md, sumber-data.md, riset-kreatif.md, bukti/
data/bersih/            3 CSV dari BPS Jateng (kemiskinan, TPT, RLS)
data/peta/              batas 35 kab/kota (GADM, diberi kode BPS)
data/sampel/            potongan kecil: kemiskinan 2026 (36 baris)
analisis/               bangun_data.py (4 lapis analitik), rakit_html.py (menanam data ke dasbor)
dasbor/                 templat.html, data.json, index.html (hasil akhir)
```

## Mengulang analisis
```bash
python3 analisis/bangun_data.py   # baca data/bersih/*.csv, tulis dasbor/data.json
python3 analisis/rakit_html.py    # tanam data.json + CSV ke dasbor/index.html
```
Butuh Python 3 dengan `pandas`, `numpy`, `scipy`.

## Temuan utama (dari data, bisa dicek di dasbor)
- P0 Jawa Tengah turun dari 16,11% (2010) ke 9,21% (Maret 2026); penduduk miskin turun 1,93 juta orang.
- Peringkat wilayah hampir tidak berubah: korelasi peringkat P0 2010 vs 2026 ρ = 0,94. Brebes tertinggi pada 2026 (13,89%).
- Rata-rata lama sekolah paling terkait dengan P0 antarwilayah (r = −0,68, n = 35); pengangguran terbuka tidak (r = 0,16, p = 0,36).
- Model terbaik (drift teredam) hanya 3,2% lebih akurat daripada tebakan naif pada backtest 350 tebakan (MAE 0,553 vs 0,571 poin).

## Anggota
Abrar Mohammad Fathur (12010223140022) · Muhammad Dezra Aria (12010223140038) · Samuel Pinondang Simanjuntak (12010223140072). Rincian peran di `00-admin/anggota.md`.

## Atribusi
- Data kemiskinan, TPT, dan RLS: © Badan Pusat Statistik Provinsi Jawa Tengah, diolah. <https://jateng.bps.go.id>
- Batas wilayah: GADM (<https://gadm.org>), melalui <https://github.com/rifani/geojson-political-indonesia>. GADM bebas untuk penggunaan akademik/non-komersial.
- Rancangan antarmuka: pedoman *ui-ux-pro-max* dan struktur komponen Stat Card (chatcn) di 21st.dev.

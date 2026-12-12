# HARNESS

Penanggung jawab: Abrar Mohammad Fathur · diperbarui 12 Des 2026 · direview: Abrar, Dezra, Samuel

```
Harness       : Claude Code (Anthropic), dipakai lewat aplikasi Claude (desktop, tab Code) di laptop Abrar,
                bekerja langsung di folder repo ini.
Biaya         : butuh langganan Claude berbayar (Pro ke atas). Pro US$20 per bulan bila dibayar bulanan.
                Sumber: https://claude.com/pricing, dicek 26 Nov 2026. Paket Free tidak termasuk Claude Code.
Agent Skills  : didukung (SKILL.md), folder .claude/skills/ di repo atau folder skill harness
File instruksi: CLAUDE.md berisi "@AGENTS.md", sehingga AGENTS.md ikut dibaca di awal setiap sesi
Bukti GitHub  : commit dari harness dengan baris Co-authored-by, lihat bagian "Bukti commit"
Aplikasi lain : situs BPS Jawa Tengah lewat panel browser aplikasi Claude, lihat bagian "Sambungan"
```

## Lima langkah Paket Dasar 3 (slide 7)
| Langkah | Hasil |
|---|---|
| 1. Pilih | Claude Code mendukung Agent Skills, bisa membaca repo, menjalankan perintah (Python, git, `gh`), dan membuat commit. Biaya: berlangganan (lihat di atas). |
| 2. Pasang | Dipasang di laptop Abrar, masuk dengan akun Abrar. Dezra memakai Claude dari akunnya sendiri (commit `b47191d`). |
| 3. Buka repo | AI diminta membaca `README.md` lalu meringkasnya dalam dua kalimat. Hasil (12 Des 2026): *"Repo ini berisi Lentera Jateng, dasbor analitik kemiskinan 35 kabupaten/kota Jawa Tengah 2010–2026 dari tabel BPS dengan empat lapis analitik. Datanya ada di `data/bersih/`, dihitung oleh `analisis/bangun_data.py`, dan ditanam ke satu berkas `dasbor/index.html`."* Sesuai isi README. |
| 4. Commit pertama | Commit dari harness dengan baris `Co-authored-by`, lalu push. Tautan di bawah. |

| Anggota | Harness | Akun sendiri | Bukti |
|---|---|---|---|
| Abrar | Claude Code (aplikasi Claude desktop) | ya | commit di bawah |
| Dezra | Claude (aplikasi Claude) | ya | <https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/commit/b47191d> |
| Samuel | antarmuka web GitHub (committer tercatat "GitHub") | ya | <https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/commit/05ca823> dari akun `samuelwork3333-cpu` |

## Bukti commit
- Commit TK1 lama dari harness dengan baris `Co-authored-by`: <https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/commit/d0b09ff8e4f2e196bf051e9661e308450111fb60> (`d0b09ff`, 26 Nov 2026).
- Commit TK1 Lentera Jateng dari harness, dengan baris `Co-Authored-By: Claude Opus 5.5`: <https://github.com/abrarmf/Lab-Sains-Data-B-Kelompok-2/commit/1a836bf34d855a24a6274705a804863559141388> (`1a836bf`, 12 Des 2026).

## Sambungan ke aplikasi lain (Paket Dasar 5, slide 9)
```
Aplikasi : situs BPS Provinsi Jawa Tengah, tabel "Kemiskinan Menurut Kabupaten/Kota di Provinsi Jawa Tengah"
           https://jateng.bps.go.id/id/statistics-table/2/MzQjMg==/kemiskinan-menurut-kabupaten-kota-di-provinsi-jawa-tengah.html
Cara     : panel browser bawaan aplikasi Claude (alat browser harness). Satu tahun per permintaan, tidak massal.
           Endpoint JSON BPS butuh WebAPI key, jadi tidak dipakai (tidak ada kunci yang disimpan).
Uji      : AI membuka tabel tahun 2026 dan melaporkan 36 baris (provinsi + 35 kab/kota) x 4 kolom
           (wilayah, garis kemiskinan, jumlah penduduk miskin, P0). Tabel "Terakhir Diperbarui: 21 Oktober 2026".
Dicek    : 108 nilai di tabel dicocokkan dengan data/bersih/kemiskinan_kabkota_2010_2026.csv tahun 2026
           → 0 selisih (12 Des 2026). Direview: Abrar, Dezra, Samuel.
Bukti    : 01-riset/bukti/2026-12-06_bps-jateng-tabel-kemiskinan-2026.jpg
```
Alur cadangan bila panel browser tidak tersedia: unduh tabel BPS sebagai CSV/XLSX lewat tombol **Unduh** → simpan di `data/mentah/` (tidak di-commit) → bersihkan ke `data/bersih/` → AI membaca dari sana.

## Alat lain yang dipakai di proyek

| Alat | Untuk apa | Catatan |
|---|---|---|
| Shell + Python (pandas, numpy, scipy, duckdb) | `analisis/`, ETL dan query database, cek checksum | `requirements.txt` |
| Chrome tanpa layar | Merender dasbor di 1366 px dan 390 px untuk mencari error | – |
| Skill `ui-ux-pro-max`, `dataviz`; konektor 21st.dev | Sistem desain dasbor, palet peta, referensi kartu angka | Lihat `SKILL-TERPASANG.md` |
| Artifact Claude | Menerbitkan `dasbor/index.html` sebagai halaman daring privat milik Abrar | Berbagi tautan diatur pemilik di claude.ai |

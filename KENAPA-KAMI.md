# KENAPA KAMI (v2 — Lentera Jateng)

Penanggung jawab: Muhammad Dezra Aria · draf AI 6 Des 2026 · v1 (proyek harga bumbu) ada di riwayat git / tag `tugas-1`

## Masalah
Angka kemiskinan kabupaten/kota sudah dipublikasikan BPS setiap tahun, tetapi dalam bentuk tabel per tahun. Untuk menjawab "wilayah mana yang didahulukan tahun depan?", perencana harus menggabungkan sendiri belasan tabel, mencari faktor pendamping di tabel lain, dan menebak arah tahun berikutnya.

## Yang kami buat
Satu dasbor yang menggabungkan 17 tahun data kemiskinan, TPT, dan RLS untuk 35 kab/kota, lalu menjawab empat pertanyaan (deskriptif → preskriptif). Semua angka dihitung skrip yang bisa dijalankan ulang, dan setiap halaman menjelaskan cara analisisnya.

## Alternatif dan kapan alternatif lebih baik

| Alternatif | Biaya | Kelebihan | Celah | Kapan alternatif lebih baik |
|---|---|---|---|---|
| Tabel BPS langsung | Gratis | Resmi, selalu terbaru | Satu tahun per tampilan; tanpa tren, peta, perkiraan, prioritas | Bila hanya butuh angka satu wilayah satu tahun |
| Excel/Sheets buatan sendiri | Gratis, butuh waktu menyalin | Fleksibel, akrab | Rawan salah salin; tidak ada uji model; sulit dibagikan dalam bentuk interaktif | Bila tim sudah punya templat sendiri dan tidak butuh peta/model |
| Data mikro Susenas / data penerima bantuan | Perlu izin dan pengolahan khusus | Sampai tingkat rumah tangga, bisa mengukur sasaran program | Data sensitif, tidak publik | **Selalu lebih baik untuk menentukan sasaran rumah tangga.** Lentera Jateng hanya untuk prioritas wilayah |
| Model statistik lebih canggih (regresi panel, small area estimation) | Butuh keahlian | Bisa lebih akurat dan menghitung ketidakpastian | Lebih sulit dijelaskan dan diaudit kelompok | Bila ada data tambahan dan ahli statistik |

## Celah yang kami akui
- P0 kab/kota punya galat sampel; perubahan kecil bisa bukan perubahan nyata.
- Model prediktif hanya 3,2% lebih akurat daripada tebakan naif. Lapis prediktif berguna sebagai pengingat arah, bukan angka pasti.
- Bobot indeks prioritas adalah pilihan nilai. Kami menyediakan slider, bukan satu jawaban "benar".
- Peta memakai batas GADM yang lebih tua; cukup untuk visualisasi, bukan peta resmi.

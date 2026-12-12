# KENAPA KAMI — Lentera Jateng

Penanggung jawab: Muhammad Dezra Aria · v1 (TK1), v2 (TK2), v3 (TK3) 12 Des 2026 · direview: Abrar, Dezra, Samuel
Versi proyek lama (harga bumbu) ada di cabang `arsip-tk1`.

**Pertanyaan v1:** mengapa perlu sistem database kelompok, padahal tabel BPS, spreadsheet, dan portal data pemerintah sudah ada?

## Masalah
Angka kemiskinan kabupaten/kota dirilis BPS setiap tahun, tetapi dalam bentuk tabel per tahun. Untuk menjawab "10 wilayah mana yang didahulukan tahun depan, dan arah programnya apa?", tim perencana harus menggabungkan sendiri 17 tabel kemiskinan, mencari faktor pendamping (pengangguran, lama sekolah) di tabel lain, lalu menebak arah tahun berikutnya.

## Alternatif yang sudah ada

| Alternatif | Biaya (sumber, tanggal cek) | Kelebihan | Kelemahan dan celah |
|---|---|---|---|
| **Tetap manual**: buka tabel dinamis BPS per tahun, salin angka ke catatan rapat | Rp0. Tabel BPS bebas dipakai dengan menyebut sumber ([Syarat dan Ketentuan BPS](https://jateng.bps.go.id/id/term-of-use), dibaca 6 Des 2026) | Resmi, selalu terbaru, tidak perlu alat baru | Satu tahun per tampilan; tren 17 tahun harus disalin 17 kali; tidak ada peta, faktor pendamping, perkiraan, atau urutan prioritas. Saat kami mencoba sendiri, tabel 2026 harus dibuka lewat pilihan tahun dan angkanya memakai desimal koma (`9,21`) sehingga perlu diubah sebelum dihitung |
| **Spreadsheet buatan sendiri** (Google Sheets / Excel) | Rp0 dengan akun Google pribadi; paket kantor Google Workspace mulai US$2,50 per pengguna per bulan dengan komitmen tahunan ([workspace.google.com/pricing](https://workspace.google.com/pricing?hl=id), dicek 12 Des 2026) | Fleksibel, sudah akrab bagi perencana | Data disalin tangan (rawan salah salin); rumus harus diperbaiki tiap tahun bertambah; tidak ada uji model terhadap tebakan naif; tidak ada saran prioritas |
| **Satu Data Jawa Tengah** ([data.jatengprov.go.id](https://data.jatengprov.go.id)) | Rp0, portal publik pemerintah (dibuka 6 Des 2026) | Banyak berkas dari tiap pemda | Pencarian "penduduk miskin" memberi 333 dataset, kebanyakan XLSX per kabupaten per tahun dengan format berbeda (mis. Brebes 2017). Perlu dirapikan dulu sebelum bisa dibandingkan; tidak ada analisis |
| **Data mikro Susenas / data penerima bantuan** | Perlu permohonan resmi ke BPS/Kemensos; tarifnya **perlu dicek** | Sampai tingkat rumah tangga | Data sensitif, tidak publik, butuh izin dan keahlian khusus |

Catatan: tidak ada ulasan pengguna publik untuk tabel BPS atau Satu Data, jadi celah di atas berasal dari mencoba sendiri (lihat `01-riset/riset-kreatif.md`).

## Alasan kami dibuat
Satu database yang menggabungkan 17 tahun kemiskinan + pengangguran (TPT) + lama sekolah (RLS) untuk 35 kab/kota, lalu menjawab empat pertanyaan di `01-riset/keputusan-dan-pertanyaan.md` dalam satu dasbor. Bukti awal kebutuhannya: menyusun tren 2010–2026 saja butuh 17 kali membuka tabel BPS (`01-riset/sumber-data.md`), dan tidak satu pun alternatif di atas memberi urutan prioritas wilayah.

## Kapan alternatif lebih baik
- **Tabel BPS langsung** lebih baik bila yang dibutuhkan hanya angka satu wilayah untuk satu tahun.
- **Spreadsheet sendiri** lebih baik bila tim sudah punya templat dan tidak membutuhkan peta, model, atau urutan prioritas.
- **Data mikro Susenas / penerima bantuan** selalu lebih baik untuk menentukan **rumah tangga** sasaran. Lentera Jateng hanya untuk prioritas **wilayah**.

## Celah yang kami akui
- P0 kab/kota berasal dari survei sampel; perubahan kecil (di bawah ±0,5 poin) bisa bukan perubahan nyata.
- Peta memakai batas GADM yang lebih tua; cukup untuk visualisasi, bukan peta resmi.

## Perubahan v2 (TK2)
- **Bukti baru dari query kelompok:** hampir separuh penduduk miskin Jawa Tengah (47,91%) tinggal di 10 kabupaten (`sql/hasil/D4-konsentrasi-jumlah-miskin.csv`), dan lima di antaranya tidak masuk 10 P0 tertinggi (`D2`). Tabel BPS satu tahun hanya menampilkan P0 dan jumlah berdampingan, tanpa pangsa kumulatif; perencana yang hanya mengurutkan P0 akan melewatkan Banyumas, Cilacap, Grobogan, Magelang, dan Demak.
- **Bukti untuk arah program:** P0 2025 turun bertahap dari 10,59% (RLS rendah) ke 7,07% (RLS tinggi) (`G1`), sedangkan beda kelompok TPT hanya 0,22 poin (`G2`). Tidak satu pun alternatif di atas menggabungkan tabel kemiskinan dengan tabel RLS dan TPT.
- **Biaya dicek ulang 12 Des 2026:** tabel BPS dan Satu Data tetap gratis; Google Workspace tetap mulai US$2,50/pengguna/bulan (komitmen tahunan).
- **Kapan alternatif lebih baik (diperbarui):** bila perencana hanya butuh **urutan P0 satu tahun**, tabel BPS sudah cukup, karena 10 teratas P0 2026 (`D2`) bisa dibaca langsung di sana. Database kami baru berguna bila keputusan juga memperhitungkan jumlah penduduk miskin, tren, dan faktor pendamping.

## Perubahan v3 (TK3)
- **Bukti baru dari preskriptif:** aturan prioritas kami, diuji pada tahun asal 2022–2025, menjangkau rata-rata **46,4%** penduduk miskin tahun berikutnya, dibanding **43,4%** bila perencana hanya memilih 10 P0 tertinggi seperti yang bisa dibaca dari tabel BPS (`preskriptif/saran-prioritas.md`). Tidak satu pun alternatif memberi urutan prioritas, arah program, atau pembagian pagu.
- **Kapan alternatif lebih baik (diperbarui dari evaluasi model):**
  - Untuk **perkiraan P0 tahun depan**, sistem kami tidak lebih baik daripada membaca angka tahun ini di tabel BPS: pada data latih 2017–2022 tidak ada model yang mengalahkan tebakan naif, sehingga perkiraan resmi 2027 = angka 2026 (`model/hasil-evaluasi.md`).
  - Bila tujuan rapat adalah **wilayah dengan tingkat kemiskinan tertinggi**, tabel BPS (urutan P0) sudah cukup: cara itu menangkap 10 dari 10 wilayah P0 tertinggi tahun berikutnya, sedangkan indeks kami rata-rata 7,25.
  - Sistem kami lebih berguna bila rapat ingin **menjangkau paling banyak penduduk miskin** dan membutuhkan alasan arah program per wilayah.
- **Biaya dicek ulang 12 Des 2026:** tidak berubah dari v2.

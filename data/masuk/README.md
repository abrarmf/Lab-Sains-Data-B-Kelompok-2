# data/masuk/ — tempat anggota menaruh data baru

Sebagian besar data diambil otomatis dari halaman tabel BPS oleh `etl/perbarui.py`. Folder ini untuk data yang
belum bisa diambil otomatis, misalnya tabel BPS yang baru dirilis di halaman lain atau angka revisi.

Aturan berkas:
- Nama diawali `kemiskinan_`, `tpt_`, atau `rls_`, berakhiran `.csv` (mis. `tpt_2026.csv`).
- Kolom sama persis dengan berkas di `data/bersih/`:
  - `kemiskinan_*.csv`: `tahun,kode,wilayah,garis_kemiskinan,jumlah_miskin_ribu,p0`
  - `tpt_*.csv`: `tahun,kode,tpt`
  - `rls_*.csv`: `tahun,kode,rls`
- Satu baris per wilayah-tahun; tahun baru harus lengkap 36 baris (35 kab/kota + provinsi kode 3300).
- Tidak boleh berisi data pribadi. Catat sumber dan tanggal unduh di `01-riset/sumber-data.md`.

Pada pembaruan berikutnya (jadwal Senin 06.00 WIB atau `python etl/perbarui.py`), berkas dicek mutunya.
Bila lolos, isinya masuk `data/bersih/` dan berkasnya dipindah ke `data/masuk/arsip/`.
Bila tidak lolos, berkas dibiarkan di sini, data tidak dimuat, dan `log/pembaruan.md` mencatat PERINGATAN.

# Log pembaruan data

Dibuat otomatis oleh `etl/perbarui.py` dari `log/pembaruan.csv` (satu baris per pembaruan).
Jadwal: GitHub Actions tiap Senin 06.00 WIB (`.github/workflows/perbarui.yml`), atau dijalankan manual.
Kolom **tindakan** diisi penanggung jawab data di `log/pembaruan.csv` setelah memeriksa setiap PERINGATAN.
MAE = rata-rata selisih perkiraan P0 dengan angka BPS (poin persen) pada tahun target terbaru; rinciannya di `model/evaluasi-ulang.csv`.

| waktu (WIB) | pemicu | sumber dicek | baris baru | nilai berubah | ganda | kosong | MAE model aktif | MAE naif | status | tindakan |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-12 22.21 | manual (lokal) | kemiskinan 2026 (BPS 2026-10-21); tpt 2025 (BPS 2025-11-06); rls 2026 (BPS 2026-11-05); data/masuk: 0 berkas | 0 | 0 | 0 | 0 | – | – | OK, tidak ada data baru; database, model, dan dasbor dibangun ulang | – |
| 2026-12-12 22.22 | manual (lokal) | kemiskinan 2026 (BPS 2026-10-21); tpt 2025 (BPS 2025-11-06); rls 2026 (BPS 2026-11-05); data/masuk: 1 berkas | 0 | 0 | 8 | 0 | – | – | PERINGATAN: 8 baris ganda di tabel tpt. Data tidak dimuat. | Uji sengaja: data/masuk/tpt_uji-ganda.csv berisi 8 baris TPT 2025 yang digandakan. Peringatan benar, data/bersih tidak berubah; berkas uji dihapus, pembaruan dijalankan ulang (AI, atas perintah Abrar) |
| 2026-12-12 22.22 | manual (lokal) | kemiskinan 2026 (BPS 2026-10-21); tpt 2025 (BPS 2025-11-06); rls 2026 (BPS 2026-11-05); data/masuk: 0 berkas | 0 | 0 | 0 | 0 | – | – | OK, tidak ada data baru; database, model, dan dasbor dibangun ulang | – |
| 2026-12-12 22.22 | manual (lokal) | kemiskinan 2026 (BPS 2026-10-21); tpt 2025 (BPS 2025-11-06); rls 2026 (BPS 2026-11-05); data/masuk: 0 berkas | 0 | 0 | 0 | 0 | – | – | OK, tidak ada data baru; database, model, dan dasbor dibangun ulang | – |
| 2026-12-12 22.24 | manual (Actions) | data/masuk: 0 berkas | 0 | 0 | 0 | 0 | – | – | PERINGATAN: gagal mengambil tabel BPS kemiskinan (HTTPError: HTTP Error 403: Forbidden); gagal mengambil tabel BPS tpt (HTTPError: HTTP Error 403: Forbidden); gagal mengambil tabel BPS rls (HTTPError: HTTP Error 403: Forbidden). Data tidak dimuat. | Situs BPS memakai pemeriksaan bot (Cloudflare, halaman 'Just a moment...') yang menolak server GitHub; tidak dicoba diakali. Uji akses 12 Des 2026: webapi.bps.go.id terjangkau dari runner. Ditambah jalur WebAPI resmi BPS (secret BPS_KUNCI_API); bila gagal mengambil, data/masuk tetap diproses dan sistem tetap dibangun ulang (AI, atas perintah Abrar) |
| 2026-12-12 22.30 | manual (lokal) | kemiskinan 2026 (halaman, diperbarui BPS 2026-10-21); tpt 2025 (halaman, diperbarui BPS 2025-11-06); rls 2026 (halaman, diperbarui BPS 2026-11-05); data/masuk: 0 berkas | 0 | 0 | 0 | 0 | 0,152 (regresi, 2026) | 0,241 | OK, tidak ada data baru; database, model, dan dasbor dibangun ulang | – |

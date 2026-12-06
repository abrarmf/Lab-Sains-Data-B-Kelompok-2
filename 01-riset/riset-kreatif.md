# Riset kreatif: alat yang sudah ada untuk keputusan serupa

Penanggung jawab: Muhammad Dezra Aria · draf AI 6 Des 2026. Hanya alat yang **sudah dibuka** yang dicatat.

| Temuan | Pembuat | Pertanyaan yang bisa dijawab | Yang tidak bisa | Bukti |
|---|---|---|---|---|
| [Tabel dinamis "Kemiskinan Menurut Kabupaten/Kota"](https://jateng.bps.go.id/id/statistics-table/2/MzQjMg==/kemiskinan-menurut-kabupaten-kota-di-provinsi-jawa-tengah.html) | BPS Provinsi Jawa Tengah | Deskriptif: angka resmi satu tahun untuk 35 wilayah, bisa diunduh | Membandingkan antartahun harus ganti tahun satu per satu; tidak ada peta, tren, faktor pendamping, atau perkiraan | `bukti/2026-12-06_bps-jateng-tabel-kemiskinan-2026.jpg` |
| [Satu Data Jawa Tengah](https://data.jatengprov.go.id) (katalog CKAN) | Pemprov Jateng + pemkab/pemkot | Mencari berkas kemiskinan dari tiap pemda | Berkas per kabupaten per tahun dengan format berbeda; banyak yang lama (mis. Brebes 2017). Perlu dirapikan dulu sebelum bisa dibandingkan | hasil pencarian API: 333 dataset untuk "penduduk miskin" |
| Contoh keluaran besar proyek ("Pantau Pangan Jateng", HTML satu berkas yang diberikan Abrar sebagai acuan) | tidak tercantum di berkas | Contoh pola: data tertanam di HTML, halaman per lapis analitik, backtest vs naif, saran berbasis aturan | Topiknya harga pangan, bukan kemiskinan | Dipakai sebagai acuan **struktur** saja. Nama, warna, tata letak, dan grafik Lentera Jateng dibuat berbeda |

## Apa yang diambil untuk Lentera Jateng
1. Dari tabel BPS: angka resmi dan kode wilayah dipakai apa adanya. Nilai tambah kami = menggabungkan 17 tahun dalam satu tampilan + peta.
2. Dari kekurangan Satu Data: satu format data yang rapi (`data/bersih/`) dengan kamus data, bisa diunduh langsung dari dasbor.
3. Dari contoh mata kuliah: empat lapis analitik, penjelasan metode di tiap halaman, dan uji jujur terhadap tebakan naif.

## Belum dibuka (jangan dikutip sebelum dicek)
- Dasbor atau aplikasi pemerintah lain untuk prioritas wilayah kemiskinan: **perlu dicek**, belum ada yang dibuka di sesi ini.

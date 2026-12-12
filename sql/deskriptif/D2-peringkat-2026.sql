-- D2: sepuluh kabupaten/kota dengan P0 tertinggi pada tahun terakhir
SELECT rank() OVER (ORDER BY p0 DESC) AS peringkat, nama, jenis, p0, jumlah_miskin_ribu,
       round(p0 - (SELECT p0 FROM kemiskinan WHERE kode = '3300' AND tahun = v.tahun), 2) AS selisih_dari_provinsi
FROM v_kabkota v
WHERE tahun = (SELECT MAX(tahun) FROM kemiskinan)
ORDER BY p0 DESC
LIMIT 10;

-- D3: perubahan P0 tiap kabupaten/kota dari tahun pertama ke tahun terakhir
WITH a AS (SELECT kode, nama, jenis, p0 FROM v_kabkota WHERE tahun = (SELECT MIN(tahun) FROM kemiskinan)),
     b AS (SELECT kode, p0 FROM v_kabkota WHERE tahun = (SELECT MAX(tahun) FROM kemiskinan))
SELECT a.nama, a.jenis, a.p0 AS p0_awal, b.p0 AS p0_akhir, round(b.p0 - a.p0, 2) AS ubah_poin
FROM a JOIN b USING (kode)
ORDER BY ubah_poin;

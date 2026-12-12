-- D1: P0, jumlah penduduk miskin, dan garis kemiskinan Jawa Tengah, 2010–2026
SELECT tahun,
       p0,
       jumlah_miskin_ribu,
       garis_kemiskinan,
       round(p0 - lag(p0) OVER (ORDER BY tahun), 2) AS ubah_p0
FROM kemiskinan
WHERE kode = '3300'
ORDER BY tahun;

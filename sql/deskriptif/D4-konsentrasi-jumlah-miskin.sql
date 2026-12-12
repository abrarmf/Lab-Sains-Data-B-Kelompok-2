-- D4: di mana penduduk miskin tinggal — 10 wilayah dengan jumlah terbanyak pada tahun terakhir,
--     pangsa terhadap total provinsi dan pangsa kumulatif
WITH t AS (SELECT MAX(tahun) AS th FROM kemiskinan),
     tot AS (SELECT jumlah_miskin_ribu AS total FROM kemiskinan, t WHERE kode = '3300' AND tahun = th)
SELECT nama, jenis, jumlah_miskin_ribu, p0,
       round(100 * jumlah_miskin_ribu / total, 2) AS pangsa_persen,
       round(100 * SUM(jumlah_miskin_ribu) OVER (ORDER BY jumlah_miskin_ribu DESC) / total, 2) AS pangsa_kumulatif
FROM v_kabkota, t, tot
WHERE tahun = th
ORDER BY jumlah_miskin_ribu DESC
LIMIT 10;

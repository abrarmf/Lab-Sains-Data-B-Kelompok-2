-- D5: sebaran P0 35 kabupaten/kota per tahun (tanpa pembobotan penduduk)
SELECT v.tahun,
       round(MIN(v.p0), 2)            AS p0_min,
       round(median(v.p0), 2)         AS p0_median,
       round(MAX(v.p0), 2)            AS p0_maks,
       round(stddev_samp(v.p0), 2)    AS p0_sd,
       COUNT(*) FILTER (WHERE v.p0 > p.p0) AS n_di_atas_provinsi
FROM v_kabkota v
JOIN kemiskinan p ON p.tahun = v.tahun AND p.kode = '3300'
GROUP BY v.tahun
ORDER BY v.tahun;

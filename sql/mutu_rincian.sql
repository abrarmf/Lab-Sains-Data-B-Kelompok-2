-- mutu_rincian.sql — rincian temuan nomor 8 dan 9 di mutu.sql. Hanya membaca.
WITH k AS (SELECT CAST(tahun AS INTEGER) AS tahun, kode, wilayah,
                  CAST(jumlah_miskin_ribu AS DOUBLE) AS jml, CAST(p0 AS DOUBLE) AS p0
           FROM stg_kemiskinan)
SELECT 'selisih provinsi vs jumlah kab/kota (ribu jiwa)' AS temuan, CAST(tahun AS VARCHAR) AS tahun,
       'Provinsi Jawa Tengah' AS wilayah, round(selisih, 2) AS nilai
FROM (SELECT tahun, MAX(CASE WHEN kode = '3300' THEN jml END) - SUM(CASE WHEN kode <> '3300' THEN jml END) AS selisih
      FROM k GROUP BY tahun)
WHERE abs(selisih) > 0.15
UNION ALL
SELECT 'lonjakan P0 > 3 poin (poin persen)', CAST(tahun - 1 AS VARCHAR) || '→' || CAST(tahun AS VARCHAR), wilayah, round(d, 2)
FROM (SELECT tahun, wilayah, p0 - lag(p0) OVER (PARTITION BY kode ORDER BY tahun) AS d FROM k)
WHERE abs(d) > 3
ORDER BY 1, 2, 3;

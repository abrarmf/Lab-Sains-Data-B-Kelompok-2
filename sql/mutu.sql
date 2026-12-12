-- mutu.sql — pemeriksaan mutu data. Hanya membaca, tidak mengubah data.
-- Satu baris per pemeriksaan: tabel, jenis pemeriksaan, jumlah temuan.
WITH
k AS (SELECT * FROM stg_kemiskinan),
dup AS (
    SELECT 'kemiskinan' AS tabel, COUNT(*) - COUNT(DISTINCT (tahun, kode)) AS n FROM stg_kemiskinan
    UNION ALL SELECT 'tpt', COUNT(*) - COUNT(DISTINCT (tahun, kode)) FROM stg_tpt
    UNION ALL SELECT 'rls', COUNT(*) - COUNT(DISTINCT (tahun, kode)) FROM stg_rls
),
kosong AS (
    SELECT 'kemiskinan' AS tabel,
           COUNT(*) FILTER (WHERE NULLIF(trim(garis_kemiskinan), '') IS NULL
                               OR NULLIF(trim(jumlah_miskin_ribu), '') IS NULL
                               OR NULLIF(trim(p0), '') IS NULL) AS n FROM stg_kemiskinan
    UNION ALL SELECT 'tpt', COUNT(*) FILTER (WHERE NULLIF(trim(tpt), '') IS NULL) FROM stg_tpt
    UNION ALL SELECT 'rls', COUNT(*) FILTER (WHERE NULLIF(trim(rls), '') IS NULL) FROM stg_rls
),
janggal AS (
    SELECT 'kemiskinan' AS tabel,
           COUNT(*) FILTER (WHERE TRY_CAST(p0 AS DOUBLE) NOT BETWEEN 0 AND 100
                               OR TRY_CAST(garis_kemiskinan AS DOUBLE) <= 0
                               OR TRY_CAST(jumlah_miskin_ribu AS DOUBLE) <= 0
                               OR TRY_CAST(tahun AS INTEGER) NOT BETWEEN 2010 AND year(current_date)) AS n FROM stg_kemiskinan
    UNION ALL SELECT 'tpt', COUNT(*) FILTER (WHERE TRY_CAST(tpt AS DOUBLE) NOT BETWEEN 0 AND 100) FROM stg_tpt
    UNION ALL SELECT 'rls', COUNT(*) FILTER (WHERE TRY_CAST(rls AS DOUBLE) NOT BETWEEN 0 AND 20) FROM stg_rls
),
ejaan AS (   -- satu kode dengan lebih dari satu ejaan nama, atau nama dengan spasi berlebih
    SELECT 'kemiskinan' AS tabel,
           (SELECT COUNT(*) FROM (SELECT kode FROM k GROUP BY kode HAVING COUNT(DISTINCT trim(wilayah)) > 1))
         + (SELECT COUNT(*) FROM k WHERE wilayah <> trim(wilayah)) AS n
),
desimal AS ( -- angka yang masih memakai koma desimal (format situs BPS)
    SELECT 'kemiskinan' AS tabel,
           COUNT(*) FILTER (WHERE garis_kemiskinan LIKE '%,%' OR jumlah_miskin_ribu LIKE '%,%' OR p0 LIKE '%,%') AS n
    FROM stg_kemiskinan
    UNION ALL SELECT 'tpt', COUNT(*) FILTER (WHERE tpt LIKE '%,%') FROM stg_tpt
    UNION ALL SELECT 'rls', COUNT(*) FILTER (WHERE rls LIKE '%,%') FROM stg_rls
),
tanpa_wilayah AS ( -- kode di tabel TPT/RLS yang tidak ada di tabel kemiskinan
    SELECT 'tpt' AS tabel, COUNT(*) AS n FROM stg_tpt WHERE kode NOT IN (SELECT kode FROM k)
    UNION ALL SELECT 'rls', COUNT(*) FROM stg_rls WHERE kode NOT IN (SELECT kode FROM k)
),
n_tahun AS (SELECT COUNT(DISTINCT tahun) AS n FROM stg_kemiskinan),
hilang AS (  -- pasangan wilayah-tahun yang tidak ada (36 wilayah × semua tahun di tabel kemiskinan)
    SELECT 'tpt' AS tabel, 36 * (SELECT n FROM n_tahun) - COUNT(*) AS n FROM stg_tpt
    UNION ALL SELECT 'rls', 36 * (SELECT n FROM n_tahun) - COUNT(*) FROM stg_rls
),
provinsi AS ( -- jumlah penduduk miskin provinsi vs jumlah 35 kab/kota, selisih > 0,15 ribu
    SELECT 'kemiskinan' AS tabel, COUNT(*) AS n FROM (
        SELECT tahun,
               MAX(CASE WHEN kode = '3300' THEN CAST(jumlah_miskin_ribu AS DOUBLE) END)
             - SUM(CASE WHEN kode <> '3300' THEN CAST(jumlah_miskin_ribu AS DOUBLE) END) AS selisih
        FROM k GROUP BY tahun) WHERE abs(selisih) > 0.15
),
lonjakan AS ( -- perubahan P0 satu wilayah lebih dari 3 poin dalam setahun
    SELECT 'kemiskinan' AS tabel, COUNT(*) AS n FROM (
        SELECT abs(CAST(p0 AS DOUBLE) - lag(CAST(p0 AS DOUBLE)) OVER (PARTITION BY kode ORDER BY CAST(tahun AS INTEGER))) AS d
        FROM k) WHERE d > 3
)
SELECT tabel, '1. baris ganda (tahun, kode)' AS pemeriksaan, n FROM dup
UNION ALL SELECT tabel, '2. nilai kosong', n FROM kosong
UNION ALL SELECT tabel, '3. nilai di luar rentang wajar', n FROM janggal
UNION ALL SELECT tabel, '4. ejaan nama berbeda / spasi berlebih', n FROM ejaan
UNION ALL SELECT tabel, '5. desimal koma', n FROM desimal
UNION ALL SELECT tabel, '6. kode tanpa pasangan di tabel kemiskinan', n FROM tanpa_wilayah
UNION ALL SELECT tabel, '7. pasangan wilayah-tahun tidak tersedia (36 wilayah × tahun kemiskinan)', n FROM hilang
UNION ALL SELECT tabel, '8. tahun dengan selisih provinsi vs jumlah kab/kota > 0,15 ribu', n FROM provinsi
UNION ALL SELECT tabel, '9. lonjakan P0 > 3 poin dalam setahun', n FROM lonjakan
ORDER BY pemeriksaan, tabel;

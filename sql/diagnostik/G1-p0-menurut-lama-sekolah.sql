-- G1: dugaan "wilayah dengan lama sekolah (RLS) rendah punya P0 lebih tinggi".
--     Bandingkan tiga kelompok RLS (tertil) pada tahun terakhir yang punya P0, TPT, dan RLS (2025).
WITH x AS (
    SELECT v.kode, v.nama, v.p0, r.rls, ntile(3) OVER (ORDER BY r.rls) AS tertil
    FROM v_kabkota v JOIN rls r USING (tahun, kode)
    WHERE v.tahun = 2025
)
SELECT CASE tertil WHEN 1 THEN '1. RLS rendah' WHEN 2 THEN '2. RLS sedang' ELSE '3. RLS tinggi' END AS kelompok,
       COUNT(*) AS n_wilayah,
       round(MIN(rls), 2) || '–' || round(MAX(rls), 2) AS rentang_rls,
       round(AVG(p0), 2)    AS rata_p0,
       round(median(p0), 2) AS median_p0
FROM x
GROUP BY tertil
ORDER BY tertil;

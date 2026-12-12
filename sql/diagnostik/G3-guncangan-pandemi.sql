-- G3: dugaan "pandemi memukul kota lebih keras daripada kabupaten".
--     Bandingkan perubahan TPT 2019→2020 dan P0 2019→2021 antara kabupaten dan kota.
WITH p AS (
    SELECT kode, jenis,
           MAX(p0) FILTER (WHERE tahun = 2019) AS p0_2019,
           MAX(p0) FILTER (WHERE tahun = 2021) AS p0_2021
    FROM v_kabkota GROUP BY kode, jenis
),
t AS (
    SELECT kode,
           MAX(tpt) FILTER (WHERE tahun = 2019) AS tpt_2019,
           MAX(tpt) FILTER (WHERE tahun = 2020) AS tpt_2020
    FROM tpt GROUP BY kode
)
SELECT jenis,
       COUNT(*) AS n_wilayah,
       round(AVG(tpt_2020 - tpt_2019), 2) AS rata_naik_tpt_2019_2020,
       round(AVG(p0_2021 - p0_2019), 2)   AS rata_naik_p0_2019_2021,
       COUNT(*) FILTER (WHERE p0_2021 > p0_2019) AS n_p0_naik
FROM p JOIN t USING (kode)
GROUP BY jenis
ORDER BY jenis;

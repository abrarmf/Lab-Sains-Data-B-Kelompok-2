-- G2: dugaan "wilayah dengan pengangguran terbuka (TPT) tinggi punya P0 lebih tinggi".
--     Bandingkan wilayah di atas vs di bawah median TPT 2025, dipisah kabupaten dan kota.
WITH x AS (
    SELECT v.nama, v.jenis, v.p0, t.tpt
    FROM v_kabkota v JOIN tpt t USING (tahun, kode)
    WHERE v.tahun = 2025
),
m AS (SELECT median(tpt) AS med FROM x)
SELECT CASE WHEN tpt > med THEN 'TPT di atas median' ELSE 'TPT di bawah/sama median' END AS kelompok,
       COUNT(*) AS n_wilayah,
       COUNT(*) FILTER (WHERE jenis = 'kota') AS n_kota,
       round(AVG(tpt), 2) AS rata_tpt,
       round(AVG(p0), 2)  AS rata_p0,
       round(AVG(p0) FILTER (WHERE jenis = 'kabupaten'), 2) AS rata_p0_kabupaten
FROM x, m
GROUP BY 1
ORDER BY 1;

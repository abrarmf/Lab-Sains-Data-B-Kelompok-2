-- bersihkan.sql — dari tabel staging (teks apa adanya) ke tabel akhir.
-- Setiap langkah di sini adalah keputusan di laporan-mutu-data.md.

-- 1) WILAYAH: kode dirapikan ke 4 digit, nama di-trim, jenis dari awalan nama.
--    Bila satu kode punya lebih dari satu ejaan nama, dipakai nama tahun terakhir.
INSERT INTO wilayah
SELECT kode,
       nama,
       CASE WHEN kode = '3300' THEN 'provinsi'
            WHEN nama ILIKE 'Kota %' THEN 'kota'
            ELSE 'kabupaten' END AS jenis
FROM (
    SELECT lpad(trim(kode), 4, '0') AS kode,
           arg_max(trim(wilayah), CAST(tahun AS INTEGER)) AS nama
    FROM stg_kemiskinan
    GROUP BY 1
);

-- 2) TAHUN: 2010 sampai tahun kemiskinan terakhir; tanda pandemi dan ketersediaan tabel.
INSERT INTO tahun
SELECT t.tahun,
       t.tahun IN (2020, 2021)                                         AS pandemi,
       t.tahun IN (SELECT DISTINCT CAST(tahun AS INTEGER) FROM stg_tpt) AS ada_tpt,
       t.tahun IN (SELECT DISTINCT CAST(tahun AS INTEGER) FROM stg_rls) AS ada_rls
FROM (SELECT DISTINCT CAST(tahun AS INTEGER) AS tahun FROM stg_kemiskinan) t;

-- 3) Tabel fakta: ubah tipe (desimal koma → titik bila ada), buang baris ganda
--    (tahun, kode) dengan menyimpan satu, buang nilai di luar rentang wajar.
--    Hasil pemeriksaan: tidak ada baris ganda/kosong/di luar rentang (lihat laporan-mutu-data.md).
INSERT INTO kemiskinan
SELECT tahun, kode, gk, jml, p0
FROM (
    SELECT CAST(tahun AS INTEGER)                                    AS tahun,
           lpad(trim(kode), 4, '0')                                  AS kode,
           TRY_CAST(replace(trim(garis_kemiskinan), ',', '.') AS DOUBLE)   AS gk,
           TRY_CAST(replace(trim(jumlah_miskin_ribu), ',', '.') AS DOUBLE) AS jml,
           TRY_CAST(replace(trim(p0), ',', '.') AS DOUBLE)                 AS p0,
           row_number() OVER (PARTITION BY tahun, kode)              AS urut
    FROM stg_kemiskinan
)
WHERE urut = 1 AND gk > 0 AND jml > 0 AND p0 BETWEEN 0 AND 100;

INSERT INTO tpt
SELECT tahun, kode, tpt
FROM (
    SELECT CAST(tahun AS INTEGER) AS tahun, lpad(trim(kode), 4, '0') AS kode,
           TRY_CAST(replace(trim(tpt), ',', '.') AS DOUBLE) AS tpt,
           row_number() OVER (PARTITION BY tahun, kode) AS urut
    FROM stg_tpt
)
WHERE urut = 1 AND tpt BETWEEN 0 AND 100;

INSERT INTO rls
SELECT tahun, kode, rls
FROM (
    SELECT CAST(tahun AS INTEGER) AS tahun, lpad(trim(kode), 4, '0') AS kode,
           TRY_CAST(replace(trim(rls), ',', '.') AS DOUBLE) AS rls,
           row_number() OVER (PARTITION BY tahun, kode) AS urut
    FROM stg_rls
)
WHERE urut = 1 AND rls BETWEEN 0 AND 20;

-- 4) Tampilan bantu: kab/kota saja (tanpa baris provinsi) dengan nama dan jenis.
CREATE VIEW v_kabkota AS
SELECT k.*, w.nama, w.jenis
FROM kemiskinan k JOIN wilayah w USING (kode)
WHERE w.jenis <> 'provinsi';

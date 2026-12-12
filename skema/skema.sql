-- skema.sql — Lentera Jateng (DuckDB)
-- Lima tabel: dua tabel acuan (wilayah, tahun) dan tiga tabel fakta yang merujuk keduanya.
-- Dijalankan oleh etl/muat.py sebelum data dimuat.

CREATE TABLE wilayah (
    kode   VARCHAR PRIMARY KEY,              -- kode BPS 4 digit: 3300 provinsi, 33xx kabupaten, 337x kota
    nama   VARCHAR NOT NULL,                 -- nama sesuai tabel BPS
    jenis  VARCHAR NOT NULL CHECK (jenis IN ('provinsi', 'kabupaten', 'kota'))
);

CREATE TABLE tahun (
    tahun    INTEGER PRIMARY KEY,
    pandemi  BOOLEAN NOT NULL,               -- TRUE untuk 2020 dan 2021
    ada_tpt  BOOLEAN NOT NULL,               -- tabel TPT BPS tersedia untuk tahun ini
    ada_rls  BOOLEAN NOT NULL                -- tabel RLS BPS tersedia untuk tahun ini
);

CREATE TABLE kemiskinan (
    tahun               INTEGER NOT NULL REFERENCES tahun (tahun),
    kode                VARCHAR NOT NULL REFERENCES wilayah (kode),
    garis_kemiskinan    DOUBLE  NOT NULL CHECK (garis_kemiskinan > 0),         -- Rp/kapita/bulan
    jumlah_miskin_ribu  DOUBLE  NOT NULL CHECK (jumlah_miskin_ribu > 0),       -- ribu jiwa
    p0                  DOUBLE  NOT NULL CHECK (p0 BETWEEN 0 AND 100),         -- persen
    PRIMARY KEY (tahun, kode)
);

CREATE TABLE tpt (
    tahun  INTEGER NOT NULL REFERENCES tahun (tahun),
    kode   VARCHAR NOT NULL REFERENCES wilayah (kode),
    tpt    DOUBLE  NOT NULL CHECK (tpt BETWEEN 0 AND 100),                        -- persen angkatan kerja
    PRIMARY KEY (tahun, kode)
);

CREATE TABLE rls (
    tahun  INTEGER NOT NULL REFERENCES tahun (tahun),
    kode   VARCHAR NOT NULL REFERENCES wilayah (kode),
    rls    DOUBLE  NOT NULL CHECK (rls BETWEEN 0 AND 20),                         -- tahun
    PRIMARY KEY (tahun, kode)
);

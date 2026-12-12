# ERD Lentera Jateng

Penanggung jawab: Samuel Pinondang Simanjuntak · 12 Des 2026 · direview: Abrar, Dezra, Samuel
Skema lengkap: [`skema.sql`](skema.sql). Database: DuckDB, satu berkas `lentera.duckdb` yang dibangun ulang oleh `etl/muat.py`.

```mermaid
erDiagram
    WILAYAH ||--o{ KEMISKINAN : "punya"
    WILAYAH ||--o{ TPT : "punya"
    WILAYAH ||--o{ RLS : "punya"
    TAHUN ||--o{ KEMISKINAN : "pada"
    TAHUN ||--o{ TPT : "pada"
    TAHUN ||--o{ RLS : "pada"
    WILAYAH {
        varchar kode PK
        varchar nama
        varchar jenis
    }
    TAHUN {
        int tahun PK
        bool pandemi
        bool ada_tpt
        bool ada_rls
    }
    KEMISKINAN {
        int tahun PK,FK
        varchar kode PK,FK
        double garis_kemiskinan
        double jumlah_miskin_ribu
        double p0
    }
    TPT {
        int tahun PK,FK
        varchar kode PK,FK
        double tpt
    }
    RLS {
        int tahun PK,FK
        varchar kode PK,FK
        double rls
    }
```

## Cara membaca
- **PK** kunci utama, **FK** merujuk tabel lain. `||--o{` = satu baris di kiri punya banyak baris di kanan.
- **WILAYAH** (36 baris): provinsi `3300` + 29 kabupaten + 6 kota. Kolom `jenis` dipakai query diagnostik (kabupaten vs kota).
- **TAHUN** (17 baris, 2010–2026): tanda `pandemi` (2020–2021) dipakai query guncangan pandemi; `ada_tpt` dan `ada_rls` mencatat tahun yang tidak tersedia di tabel BPS (TPT 2016 dan 2026; RLS sebelum 2020), supaya data yang hilang terlihat, bukan ditebak.
- **KEMISKINAN, TPT, RLS**: satu baris per wilayah-tahun, kunci gabungan `(tahun, kode)`.

## Kecocokan dengan kamus data
Setiap kolom di ERD ada di `kamus-data.md`: `tahun`, `kode`, `garis_kemiskinan`, `jumlah_miskin_ribu`, `p0`, `tpt`, `rls`. Kolom baru hanya turunan yang dijelaskan di sini: `wilayah.jenis` (dari awalan nama "Kabupaten"/"Kota"), `tahun.pandemi`, `tahun.ada_tpt`, `tahun.ada_rls`.

"""
muat.py — membangun database Lentera Jateng dari nol.

Urutan: hapus lentera.duckdb lama → buat tabel (skema/skema.sql) → muat CSV ke tabel
staging apa adanya (semua kolom teks) → bersihkan dan isi tabel akhir (etl/bersihkan.sql)
→ cetak jumlah baris per tabel.

Jalankan dari akar repo:  python etl/muat.py
Butuh: duckdb (lihat requirements.txt).
"""
from pathlib import Path

import duckdb

AKAR = Path(__file__).resolve().parents[1]
DB = AKAR / "lentera.duckdb"
SUMBER = AKAR / "data" / "bersih"          # CSV siap muat (peran data/sumber/ di deck TK2)
CSV = {
    "stg_kemiskinan": SUMBER / "kemiskinan_kabkota_2010_2026.csv",
    "stg_tpt": SUMBER / "tpt_kabkota.csv",
    "stg_rls": SUMBER / "rls_kabkota.csv",
}


def bangun(db_path: Path = DB, cetak: bool = True, csv: dict | None = None) -> duckdb.DuckDBPyConnection:
    """csv: peta tabel staging → berkas CSV; bawaan data/bersih/. etl/perbarui.py memakai ini
    untuk membangun database percobaan dari data gabungan sebelum data/bersih/ diubah."""
    csv = csv or CSV
    for p in (db_path, db_path.with_suffix(".duckdb.wal")):
        if p.exists():
            p.unlink()
    con = duckdb.connect(str(db_path))
    con.execute((AKAR / "skema" / "skema.sql").read_text(encoding="utf-8"))

    # 1) staging: CSV dimuat apa adanya sebagai teks, supaya pemeriksaan mutu melihat isi asli
    for tabel, berkas in csv.items():
        con.execute(f"CREATE TABLE {tabel} AS SELECT * FROM read_csv(?, all_varchar = true, header = true)",
                    [berkas.as_posix()])
    staging = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in csv}

    # 2) bersihkan dan isi tabel akhir
    con.execute((AKAR / "etl" / "bersihkan.sql").read_text(encoding="utf-8"))

    if cetak:
        print(f"database: {db_path.name}")
        for t, n in staging.items():
            print(f"  {t:<16}{n:>5} baris dimuat dari {csv[t].name}")
        for t in ["wilayah", "tahun", "kemiskinan", "tpt", "rls"]:
            n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            print(f"  {t:<16}{n:>5}")
    return con


if __name__ == "__main__":
    bangun().close()

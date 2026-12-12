"""
jalankan.py — menjalankan semua query di sql/ terhadap lentera.duckdb dan menyimpan
hasilnya sebagai CSV di sql/hasil/ (nama berkas sama dengan nama query).

Jalankan dari akar repo, setelah etl/muat.py:  python sql/jalankan.py
"""
from pathlib import Path

import duckdb

AKAR = Path(__file__).resolve().parents[1]
SQL = AKAR / "sql"
HASIL = SQL / "hasil"


def main() -> None:
    con = duckdb.connect(str(AKAR / "lentera.duckdb"), read_only=True)
    HASIL.mkdir(exist_ok=True)
    berkas = [SQL / "mutu.sql", SQL / "mutu_rincian.sql"]
    berkas += sorted((SQL / "deskriptif").glob("*.sql")) + sorted((SQL / "diagnostik").glob("*.sql"))
    for f in berkas:
        df = con.execute(f.read_text(encoding="utf-8")).df()
        keluar = HASIL / (f.stem + ".csv")
        df.to_csv(keluar, index=False, lineterminator="\n")
        print(f"{f.relative_to(AKAR).as_posix():<45} {len(df):>3} baris → {keluar.relative_to(AKAR).as_posix()}")
    con.close()


if __name__ == "__main__":
    main()

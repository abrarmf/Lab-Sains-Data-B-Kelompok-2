"""
jalankan_semua.py — membangun seluruh sistem Lentera Jateng dari nol dengan satu perintah.

  1. etl/muat.py              CSV di data/bersih/ → lentera.duckdb (TK2)
  2. sql/jalankan.py          query mutu, deskriptif, diagnostik → sql/hasil/*.csv (TK2)
  3. model/prediksi.py        model vs naif, latih 2017–2022 / uji 2023–2026 → tabel + hasil-evaluasi.md (TK3)
  3b. model/evaluasi_ulang.py evaluasi ulang tiap pembaruan + aturan tindak lanjut + perkiraan resmi (Tugas Besar)
  4. preskriptif/prioritas.py 10 wilayah prioritas + uji aturan → tabel + saran-prioritas.md (TK3)
  5. analisis/bangun_data.py  query database → dasbor/data.json
  6. analisis/rakit_html.py   data.json + CSV → dasbor/index.html

Pembaruan terjadwal (ambil data baru + cek mutu + semua langkah ini + log): python etl/perbarui.py
Jalankan dari akar repo:  python jalankan_semua.py
"""
import subprocess
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parent
LANGKAH = ["etl/muat.py", "sql/jalankan.py", "model/prediksi.py", "model/evaluasi_ulang.py", "preskriptif/prioritas.py",
           "analisis/bangun_data.py", "analisis/rakit_html.py"]

for skrip in LANGKAH:
    print(f"\n=== {skrip}", flush=True)
    subprocess.run([sys.executable, str(AKAR / skrip)], cwd=AKAR, check=True)
print("\nSelesai. Buka dasbor/index.html di browser.")

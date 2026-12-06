"""
rakit_html.py — menanam dasbor/data.json dan tiga CSV di data/bersih/ ke dalam
dasbor/templat.html, lalu menulis dasbor/index.html (satu berkas, bisa dibuka tanpa server).

Jalankan dari akar repo setelah bangun_data.py:  python3 analisis/rakit_html.py
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
templat = (AKAR / "dasbor" / "templat.html").read_text(encoding="utf-8")
data = (AKAR / "dasbor" / "data.json").read_text(encoding="utf-8")
csv = {f.name: f.read_text(encoding="utf-8") for f in sorted((AKAR / "data" / "bersih").glob("*.csv"))}

def aman(s: str) -> str:
    # cegah "</script>" di dalam data memutus tag script
    return s.replace("</", "<\\/")

html = (templat
        .replace("/*__DATA__*/null", aman(data))
        .replace("/*__CSV__*/null", aman(json.dumps(csv, ensure_ascii=False))))
assert "__DATA__" not in html and "__CSV__" not in html
keluar = AKAR / "dasbor" / "index.html"
keluar.write_text(html, encoding="utf-8")
print("tulis", keluar, keluar.stat().st_size, "byte")

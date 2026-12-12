"""
buat_dokumen.py — memo keputusan (angka dari database) dan ekspor PDF memo, laporan, dan slide.

1. Membaca lentera.duckdb dan log/pembaruan.csv, menulis dokumen/memo-keputusan.html.
   Setiap angka memo diambil dengan query, lalu DICOCOKKAN dengan dasbor/data.json (angka yang tampil
   di dasbor); bila ada yang berbeda, skrip berhenti.
2. Mencetak memo-keputusan.html, laporan.html, dan slide.html ke PDF dengan Chrome/Edge mode headless.

Jalankan dari akar repo, sesudah python jalankan_semua.py:  python dokumen/buat_dokumen.py
Butuh Google Chrome atau Microsoft Edge (atau variabel lingkungan CHROME berisi path browser).
"""
import html
import json
import os
import shutil
import subprocess
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
DOK = AKAR / "dokumen"
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober",
         "November", "Desember"]
LABEL_MODEL = {"naif": "angka tahun terakhir", "drift5": "tren 5 tahun", "redam": "tren teredam",
               "loglin": "tren log-linear", "regresi": "regresi"}


def f(x, n=2):
    return f"{x:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def tanggal(d):
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"


def angka_memo():
    con = duckdb.connect(str(AKAR / "lentera.duckdb"), read_only=True)
    q = lambda s: con.execute(s).df()
    prov = q("SELECT tahun, p0, jumlah_miskin_ribu FROM kemiskinan WHERE kode = '3300' ORDER BY tahun")
    sp = q("SELECT * FROM saran_prioritas ORDER BY peringkat")
    top = sp[sp.didahulukan]
    pred = q("SELECT * FROM prediksi WHERE kode = '3300'").iloc[0]
    ev = q("SELECT * FROM evaluasi_ulang ORDER BY tahun_target")
    akt = q("SELECT * FROM model_aktif").iloc[0]
    mt = q(f"SELECT tahun, mae FROM mae_tahunan WHERE model = '{akt.model}' ORDER BY mae DESC").iloc[0]
    uji = q("SELECT aturan, AVG(cakupan_penduduk_miskin_persen) c FROM uji_preskriptif GROUP BY 1").set_index("aturan").c
    tpt_th = int(con.execute("SELECT MAX(tahun) FROM tpt").fetchone()[0])
    con.close()
    d = json.loads((AKAR / "dasbor" / "data.json").read_text(encoding="utf-8"))
    lg = pd.read_csv(AKAR / "log" / "pembaruan.csv", dtype=str, keep_default_na=False)

    a = {
        "tahun": int(prov.tahun.iloc[-1]), "p0": float(prov.p0.iloc[-1]), "p0_awal": float(prov.p0.iloc[0]),
        "tahun_awal": int(prov.tahun.iloc[0]), "jumlah": float(prov.jumlah_miskin_ribu.iloc[-1]),
        "top": top, "j10": float(top.jumlah.sum()), "pagu10": float(top.pangsa_pagu_persen.sum()),
        "pred": float(pred.p0_pred), "lo": float(pred.lo), "hi": float(pred.hi), "target": int(pred.tahun_target),
        "ev": ev.iloc[-1], "akt": akt, "mae_maks": float(mt.mae), "th_maks": int(mt.tahun),
        "uji_indeks": float(uji["indeks prioritas (bobot awal)"]), "uji_p0": float(uji["10 P0 tertinggi tahun ini"]),
        "slope": d["diagnostik"]["kor"]["rls"]["slope"], "r_rls": d["diagnostik"]["kor"]["rls"]["r"],
        "r_tpt": d["diagnostik"]["kor"]["tpt"]["r"], "th_diag": d["diagnostik"]["tahun"], "tpt_th": tpt_th,
        "log": lg.iloc[-1] if len(lg) else None,
    }
    # ---- cocokkan dengan angka yang tampil di dasbor (data.json)
    R, P, PK = d["deskriptif"]["ringkas"], d["prediktif"], d["preskriptif"]
    cek = [("P0 provinsi", round(a["p0"], 2), R["p0_prov"]), ("P0 2010", round(a["p0_awal"], 2), R["p0_prov_awal"]),
           ("jumlah miskin", round(a["jumlah"], 2), R["jumlah_prov"]),
           ("perkiraan provinsi", round(a["pred"], 2), P["prov"]["p0_pred"]),
           ("batas bawah", round(a["lo"], 2), P["prov"]["lo"]), ("batas atas", round(a["hi"], 2), P["prov"]["hi"]),
           ("MAE model aktif", round(float(a["ev"].mae_aktif), 3), P["evaluasi_ulang"][-1]["mae_aktif"]),
           ("MAE naif", round(float(a["ev"].mae_naif), 3), P["evaluasi_ulang"][-1]["mae_naif"]),
           ("MAE terbesar", round(a["mae_maks"], 3), P["mae_tahunan"][a["akt"].model][str(a["th_maks"])]),
           ("uji indeks", round(a["uji_indeks"], 1), PK["uji"]["indeks prioritas (bobot awal)"]["cakupan"]),
           ("uji 10 P0", round(a["uji_p0"], 1), PK["uji"]["10 P0 tertinggi tahun ini"]["cakupan"]),
           ("model aktif", str(a["akt"].model), P["aktif"]["model"])]
    # skor bobot awal yang dihitung dasbor dari bahan: urutan 10 teratas harus sama dengan saran_prioritas
    bahan = pd.DataFrame(PK["bahan"]).T.astype(float)
    z = (bahan - bahan.min()) / (bahan.max() - bahan.min())
    for c, arah in PK["arah"].items():
        if arah < 0:
            z[c] = 1 - z[c]
    tot = sum(PK["bobot_awal"].values())
    skor = sum(z[c] * w / tot for c, w in PK["bobot_awal"].items()) * 100
    cek.append(("10 teratas", list(top.kode), list(skor.sort_values(ascending=False).index[:10])))
    salah = [(n, x, y) for n, x, y in cek if x != y]
    if salah:
        raise SystemExit(f"Angka memo tidak sama dengan dasbor: {salah}")
    print(f"cocok dengan dasbor: {len(cek)} angka/daftar")
    return a


def tulis_memo(a):
    top, akt, ev = a["top"], a["akt"], a["ev"]
    nama = lambda s: s.replace("Kabupaten ", "").replace("Kota ", "Kota ")
    daftar = ", ".join(nama(n) for n in top.nama)
    prog = lambda kata: [nama(r.nama) for r in top.itertuples() if kata in r.label]
    grad, didik, evl, perlin = prog("Graduasi"), prog("Pendidikan"), prog("Evaluasi"), prog("perlindungan")
    brebes = top.iloc[0]
    kalah = ev.aktif_vs_naif == "kalah"
    lg = a["log"]
    hari = tanggal(date.today())
    model_txt = LABEL_MODEL.get(akt.model, akt.model)
    T = f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><title>Memo keputusan · Lentera Jateng</title>
<style>
@page{{size:A4;margin:12mm 15mm}}
body{{font:10.1pt/1.36 "Segoe UI",Arial,sans-serif;color:#141b2d;margin:0}}
h1{{font-size:15pt;letter-spacing:.06em;margin:0 0 6px}}
table.kop{{border-collapse:collapse;margin:0 0 8px;font-size:10pt}} .kop td{{padding:1px 10px 1px 0;vertical-align:top}}
.saran{{border-left:4px solid #b45309;background:#fff7ed;padding:8px 12px;margin:8px 0 10px}}
.saran p{{margin:4px 0}} h2{{font-size:11pt;margin:12px 0 4px;text-transform:uppercase;letter-spacing:.05em;color:#334063}}
ul{{margin:4px 0;padding-left:18px}} li{{margin:3px 0}} .b{{font-weight:600}} .muted{{color:#5b6680;font-size:9pt}}
hr{{border:0;border-top:1px solid #d5dbe8;margin:10px 0}}
</style></head><body>
<h1>MEMO KEPUTUSAN</h1>
<table class="kop">
<tr><td>Untuk</td><td>: Tim perencana penanggulangan kemiskinan, Provinsi Jawa Tengah</td></tr>
<tr><td>Dari</td><td>: Lentera Jateng, LAB Sains Data B Kelompok 2 (Abrar, Dezra, Samuel)</td></tr>
<tr><td>Tanggal</td><td>: {hari}</td></tr>
<tr><td>Perihal</td><td>: Wilayah yang didahulukan untuk program dan anggaran {a["target"]}, berdasarkan angka BPS Maret {a["tahun"]}</td></tr>
</table>
<div class="saran">
<p class="b">Saran: dahulukan 10 kabupaten ini pada {a["target"]}: {daftar}.</p>
<p>Bila anggaran dibagi menurut skor dan jumlah penduduk miskin, sepuluh kabupaten ini mendapat sekitar <b>{f(a["pagu10"], 0)}%</b> anggaran
(Brebes sendiri {f(brebes.pangsa_pagu_persen, 1)}%). Tekankan <b>graduasi dan pemberdayaan ekonomi</b> ({len(grad)} dari 10 kabupaten);
tambahkan <b>pendidikan dan keterampilan orang dewasa</b> di {", ".join(didik)}; perluas <b>perlindungan sosial</b> di {", ".join(perlin)};
dan <b>evaluasi program yang berjalan</b> di {", ".join(evl)}, karena penurunan kemiskinannya paling lambat.</p>
</div>
<h2>Dasar angka</h2>
<ul>
<li><span class="b">Yang terjadi:</span> {f(a["p0"])}% penduduk Jawa Tengah miskin pada Maret {a["tahun"]} ({f(a["jumlah"] / 1000)} juta orang),
turun dari {f(a["p0_awal"])}% pada {a["tahun_awal"]}. Sepuluh kabupaten di atas menampung {f(a["j10"] / 1000)} juta orang miskin,
yaitu {f(100 * a["j10"] / a["jumlah"], 1)}% dari seluruh penduduk miskin Jawa Tengah. <span class="muted">(dasbor: Ringkasan; Preskriptif, catatan di bawah daftar)</span></li>
<li><span class="b">Mengapa:</span> di wilayah yang penduduk dewasanya bersekolah lebih lama, kemiskinan lebih rendah: setiap tambahan satu tahun
rata-rata lama sekolah sejalan dengan sekitar {f(abs(a["slope"]))} poin persen penduduk miskin lebih sedikit (data {a["th_diag"]}).
Pengangguran terbuka hampir tidak membedakan wilayah miskin dan tidak miskin. Ini keterkaitan antarwilayah, bukan bukti sebab-akibat.
<span class="muted">(dasbor: Diagnostik, sebaran P0 terhadap RLS dan TPT)</span></li>
<li><span class="b">Tahun depan:</span> perkiraan {f(a["pred"])}% penduduk Jawa Tengah miskin pada Maret {a["target"]}
(kemungkinan besar antara {f(a["lo"])}% dan {f(a["hi"])}%). Untuk {int(ev.tahun_target)}, perkiraan per kabupaten/kota biasanya meleset sekitar
{f(ev.mae_aktif)} poin persen; tebakan "angka tahun lalu" meleset {f(ev.mae_naif)}. Pada tahun bergejolak ({a["th_maks"]}) perkiraan pernah meleset
rata-rata {f(a["mae_maks"], 1)} poin. <span class="muted">(dasbor: Prediktif, evaluasi ulang)</span></li>
<li><span class="b">Saran:</span> daftar di atas berasal dari indeks yang menggabungkan tingkat dan jumlah kemiskinan, laju penurunan, perkiraan
tahun depan, lama sekolah, dan pengangguran. Diuji pada data 2022–2025, daftar dengan aturan ini menjangkau rata-rata {f(a["uji_indeks"], 1)}%
penduduk miskin tahun berikutnya, dibanding {f(a["uji_p0"], 1)}% bila hanya memilih 10 wilayah dengan persentase tertinggi.
<span class="muted">(dasbor: Preskriptif)</span></li>
</ul>
<h2>Keterbatasan: kapan saran ini tidak berlaku</h2>
<ul>
<li>Saran ini memilih <b>wilayah</b>, bukan rumah tangga penerima. Untuk memilih rumah tangga tetap diperlukan data penerima bantuan.</li>
<li>Angka kabupaten/kota berasal dari survei sampel; selisih di bawah 0,5 poin antarwilayah atau antartahun bisa bukan perubahan nyata.</li>
<li>Bila terjadi guncangan besar (seperti pandemi 2020–2021), perkiraan tahun depan tidak berlaku: pakai angka tahun terakhir
dan tunggu rilis BPS berikutnya. Hal yang sama berlaku bila evaluasi ulang di dasbor menunjukkan perkiraan kalah dari angka tahun lalu{" (saat ini memang kalah)" if kalah else " (saat ini tidak)"}.</li>
<li>Bobot indeks (tingkat 30, jumlah 25, laju 15, perkiraan 10, lama sekolah 10, pengangguran 10) adalah pilihan nilai. Bila rapat hanya
ingin wilayah dengan persentase tertinggi, urutan persentase BPS sudah cukup; bobot bisa diubah di dasbor bagian Preskriptif.</li>
<li>Angka pengangguran terbaru adalah {a["tpt_th"]}. Angka kemiskinan kabupaten/kota Maret {a["target"]} baru terbit sekitar Oktober {a["target"]};
sistem mengeceknya otomatis tiap Senin.</li>
</ul>
<hr>
<p class="muted">Setiap angka bisa dicek di dasbor Lentera Jateng (<code>dasbor/index.html</code>); semuanya diambil dengan query dari
<code>lentera.duckdb</code> oleh <code>dokumen/buat_dokumen.py</code> dan dicocokkan otomatis dengan dasbor. Data: BPS Provinsi Jawa Tengah (diolah).
Pengecekan data terakhir: {html.escape(lg.waktu_wib) + " WIB" if lg is not None else "–"}. Dokumen tugas kuliah, bukan dokumen resmi pemerintah,
dan tidak berafiliasi dengan BPS.</p>
</body></html>
"""
    (DOK / "memo-keputusan.html").write_text(T, encoding="utf-8")


def cari_browser():
    calon = [os.environ.get("CHROME", ""), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("msedge") or ""]
    for c in calon:
        if c and Path(c).exists():
            return c
    raise SystemExit("Chrome/Edge tidak ditemukan; isi variabel lingkungan CHROME.")


def ke_pdf(browser, nama):
    src, out = DOK / f"{nama}.html", DOK / f"{nama}.pdf"
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--run-all-compositor-stages-before-draw", "--virtual-time-budget=4000",
                    f"--print-to-pdf={out}", src.resolve().as_uri()], check=True, capture_output=True)
    print("tulis", out.relative_to(AKAR), out.stat().st_size, "byte")


if __name__ == "__main__":
    tulis_memo(angka_memo())
    b = cari_browser()
    for n in ["memo-keputusan", "laporan", "slide"]:
        if (DOK / f"{n}.html").exists():
            ke_pdf(b, n)

"""
prioritas.py — lapis preskriptif Lentera Jateng (TK3).

Keputusan (01-riset/keputusan-dan-pertanyaan.md): setiap tahun setelah rilis BPS, tim perencana
memilih 10 kabupaten/kota yang didahulukan dan arah program tiap wilayah.

Aturan (sama dengan dasbor):
 1. Enam indikator per wilayah: P0 tahun terakhir, jumlah penduduk miskin, laju perubahan P0 per tahun
    (5 tahun terakhir), perkiraan P0 tahun depan (tabel `prediksi`), RLS, TPT tahun terakhir yang ada.
 2. Tiap indikator diskalakan min–maks ke 0–1 (1 = paling butuh perhatian; RLS dibalik).
 3. Skor = rata-rata tertimbang × 100. Bobot awal 30/25/15/10/10/10 (diubah lewat slider di dasbor).
 4. Batasan: tepat 10 wilayah didahulukan (dari keputusan).
 5. Arah program: indikator (selain perkiraan) dengan skor ≥ 0,6 memicu label; maksimal 2 label per wilayah.
 6. Pangsa pagu: sebanding dengan skor × jumlah penduduk miskin, dinormalisasi ke 100% untuk 35 wilayah.
Uji: aturan dijalankan pada tahun asal 2022–2025 (data sampai tahun itu saja) dan dibandingkan dengan
cara sederhana "pilih 10 P0 tertinggi" pada hasil tahun berikutnya (2023–2026, masa uji model).

Butuh tabel dari etl/muat.py dan model/prediksi.py. Jalankan dari akar repo:  python preskriptif/prioritas.py
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
BOBOT = {"p0": 30, "jumlah": 25, "laju": 15, "pred": 10, "rls": 10, "tpt": 10}
ARAH = {"p0": 1, "jumlah": 1, "laju": 1, "pred": 1, "rls": -1, "tpt": 1}
PROGRAM = {"p0": "Graduasi & pemberdayaan ekonomi", "jumlah": "Perluas cakupan perlindungan sosial",
           "laju": "Evaluasi program (penurunan lambat)", "pred": "Pantau ketat tahun depan",
           "rls": "Pendidikan & keterampilan dewasa", "tpt": "Pelatihan kerja & padat karya"}
N_PRIORITAS = 10
ASAL_UJI = range(2022, 2026)


def bahan_tahun(con, t, pred):
    """Indikator yang sudah diketahui pada tahun asal t. pred: Series kode → perkiraan P0 t+1."""
    q = lambda sql: con.execute(sql, [t]).df().set_index("kode").iloc[:, 0]
    p0 = q("SELECT kode, p0 FROM v_kabkota WHERE tahun = ?")
    jumlah = q("SELECT kode, jumlah_miskin_ribu FROM v_kabkota WHERE tahun = ?")
    p0_5 = q("SELECT kode, p0 FROM v_kabkota WHERE tahun = ? - 5")
    rls = q("SELECT kode, rls FROM rls WHERE kode <> '3300' AND tahun = ?")
    tpt = con.execute("""SELECT kode, tpt FROM tpt WHERE kode <> '3300'
                         AND tahun = (SELECT MAX(tahun) FROM tpt WHERE tahun <= ?)""", [t]).df().set_index("kode").tpt
    return pd.DataFrame({"p0": p0, "jumlah": jumlah, "laju": (p0 - p0_5) / 5, "pred": pred, "rls": rls, "tpt": tpt})


def skor(b, bobot=BOBOT):
    z = (b - b.min()) / (b.max() - b.min()).replace(0, 1)
    for c, a in ARAH.items():
        if a < 0:
            z[c] = 1 - z[c]
    tot = sum(bobot.values())
    sc = sum(z[c] * w / tot for c, w in bobot.items()) * 100
    return sc, z


def main():
    con = duckdb.connect(str(AKAR / "lentera.duckdb"))
    y1 = con.execute("SELECT MAX(tahun) FROM kemiskinan").fetchone()[0]
    nama = con.execute("SELECT kode, nama FROM wilayah WHERE jenis <> 'provinsi'").df().set_index("kode").nama
    pred = con.execute("SELECT kode, p0_pred FROM prediksi WHERE kode <> '3300'").df().set_index("kode").p0_pred
    tpt_th = con.execute("SELECT MAX(tahun) FROM tpt WHERE tahun <= ?", [y1]).fetchone()[0]

    # ---------------- saran tahun ini
    b = bahan_tahun(con, y1, pred)
    sc, z = skor(b)
    out = b.copy()
    out["skor"] = sc
    out["nama"] = nama
    out["label"] = [
        "; ".join(PROGRAM[c] for c in sorted([c for c in BOBOT if c != "pred" and z.loc[k, c] >= 0.6],
                                             key=lambda c: -z.loc[k, c] * BOBOT[c])[:2]) or "–"
        for k in out.index]
    out["pangsa_pagu_persen"] = 100 * sc * b.jumlah / (sc * b.jumlah).sum()
    out = out.sort_values("skor", ascending=False)
    out["peringkat"] = range(1, len(out) + 1)
    out["didahulukan"] = out.peringkat <= N_PRIORITAS

    # ---------------- uji: tahun asal 2022–2025 → hasil tahun berikutnya
    galat = con.execute("""SELECT g.kode, g.tahun, g.prediksi FROM model_galat g
                           JOIN model_meta m ON g.model = m.terpilih""").df()
    uji = []
    for t in ASAL_UJI:
        pr_t = galat[galat.tahun == t + 1].set_index("kode").prediksi      # tebakan dibuat dengan data ≤ t
        bt = bahan_tahun(con, t, pr_t)
        s_t, _ = skor(bt)
        pilih_indeks = set(s_t.sort_values(ascending=False).index[:N_PRIORITAS])
        pilih_p0 = set(bt.p0.sort_values(ascending=False).index[:N_PRIORITAS])
        nxt = con.execute("SELECT kode, p0, jumlah_miskin_ribu AS j FROM v_kabkota WHERE tahun = ?", [t + 1]).df().set_index("kode")
        top_next = set(nxt.p0.sort_values(ascending=False).index[:N_PRIORITAS])
        for aturan, pilih in [("indeks prioritas (bobot awal)", pilih_indeks), ("10 P0 tertinggi tahun ini", pilih_p0)]:
            uji.append({"tahun_asal": t, "tahun_hasil": t + 1, "aturan": aturan,
                        "cakupan_penduduk_miskin_persen": 100 * nxt.loc[list(pilih), "j"].sum() / nxt.j.sum(),
                        "tertangkap_10_p0_tertinggi": len(pilih & top_next)})
    uji = pd.DataFrame(uji)
    ring = uji.groupby("aturan")[["cakupan_penduduk_miskin_persen", "tertangkap_10_p0_tertinggi"]].mean()

    simpan = out.reset_index().rename(columns={"index": "kode"})
    for nama_t, df in [("saran_prioritas", simpan), ("uji_preskriptif", uji)]:
        con.register("df_tmp", df)
        con.execute(f"CREATE OR REPLACE TABLE {nama_t} AS SELECT * FROM df_tmp")
        con.unregister("df_tmp")
    con.close()

    tulis(out, uji, ring, y1, tpt_th)
    print(out.head(N_PRIORITAS)[["nama", "skor", "p0", "jumlah", "label", "pangsa_pagu_persen"]].round(2).to_string())
    print(ring.round(2))


def f2(x, n=2):
    return f"{x:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def tulis(out, uji, ring, y1, tpt_th):
    top = out[out.didahulukan]
    ri, rp = ring.loc["indeks prioritas (bobot awal)"], ring.loc["10 P0 tertinggi tahun ini"]
    L = ["# Saran prioritas wilayah " + str(y1 + 1), "",
         "Dibuat otomatis oleh `python preskriptif/prioritas.py` dari `lentera.duckdb`. Jangan diedit tangan.",
         "Penanggung jawab: Muhammad Dezra Aria · direview: Abrar, Dezra, Samuel", "",
         "## Batasan dan aturan",
         f"- **Batasan nyata dari keputusan:** tepat **{N_PRIORITAS} kabupaten/kota** didahulukan untuk perhatian dan anggaran tahun {y1 + 1} "
         "(`01-riset/keputusan-dan-pertanyaan.md`).",
         f"- **Indikator:** P0 {y1}, jumlah penduduk miskin {y1}, laju perubahan P0 per tahun {y1 - 5}–{y1}, perkiraan P0 {y1 + 1} "
         f"(`model/hasil-evaluasi.md`), RLS {y1}, TPT {tpt_th}. Diskalakan 0–1 (1 = paling butuh perhatian; RLS dibalik).",
         "- **Bobot awal:** " + ", ".join(f"{k} {v}%" for k, v in BOBOT.items()) + ". Bobot adalah pilihan nilai; di dasbor bisa diubah lewat slider.",
         "- **Arah program:** indikator (selain perkiraan) dengan skor ≥ 0,6 memicu label; maksimal 2 label.",
         "- **Pangsa pagu:** skor × jumlah penduduk miskin, dinormalisasi ke 100% untuk 35 wilayah. "
         "Besar pagu sebenarnya diisi pengguna di dasbor; berkas ini hanya memberi persentase.", "",
         "Catatan: model prediktif yang terpilih adalah pembanding naif (lihat `model/hasil-evaluasi.md`), "
         f"jadi indikator \"perkiraan P0 {y1 + 1}\" saat ini sama dengan P0 {y1}.", "",
         f"## Saran: {N_PRIORITAS} wilayah yang didahulukan", "",
         "| # | Wilayah | Skor | P0 (%) | Jumlah miskin (ribu) | Pangsa pagu | Arah program |", "|---|---|---|---|---|---|---|"]
    for k, r in top.iterrows():
        L.append(f"| {r.peringkat} | {r.nama} | {f2(r.skor, 1)} | {f2(r.p0)} | {f2(r.jumlah)} | {f2(r.pangsa_pagu_persen, 1)}% | {r.label} |")
    L += ["", f"Sepuluh wilayah ini memuat **{f2(100 * top.jumlah.sum() / out.jumlah.sum(), 1)}%** penduduk miskin kab/kota "
          f"dan menerima **{f2(top.pangsa_pagu_persen.sum(), 1)}%** pagu bila pembagian di atas dipakai.", "",
          "## Uji aturan pada masa lalu", "",
          "Aturan dijalankan pada tahun asal 2022–2025 hanya dengan data sampai tahun itu (perkiraan diambil dari tebakan model pada masa uji), "
          "lalu dicocokkan dengan angka BPS tahun berikutnya. Pembanding: cara sederhana \"pilih 10 wilayah dengan P0 tertinggi tahun ini\".", "",
          "| Tahun asal → hasil | Aturan | Cakupan penduduk miskin tahun berikutnya | Dari 10 P0 tertinggi tahun berikutnya, yang terpilih |",
          "|---|---|---|---|"]
    for _, r in uji.iterrows():
        L.append(f"| {r.tahun_asal} → {r.tahun_hasil} | {r.aturan} | {f2(r.cakupan_penduduk_miskin_persen, 1)}% | {r.tertangkap_10_p0_tertinggi} |")
    L += [f"| **Rata-rata** | indeks prioritas | **{f2(ri.cakupan_penduduk_miskin_persen, 1)}%** | **{f2(ri.tertangkap_10_p0_tertinggi, 2)}** |",
          f"| **Rata-rata** | 10 P0 tertinggi | **{f2(rp.cakupan_penduduk_miskin_persen, 1)}%** | **{f2(rp.tertangkap_10_p0_tertinggi, 2)}** |", "",
          "## Tafsiran",
          f"- Indeks prioritas menjangkau rata-rata **{f2(ri.cakupan_penduduk_miskin_persen, 1)}%** penduduk miskin tahun berikutnya, "
          f"dibanding **{f2(rp.cakupan_penduduk_miskin_persen, 1)}%** bila hanya memilih 10 P0 tertinggi, karena indeks juga menimbang jumlah orang.",
          f"- Sebagai gantinya, indeks menangkap rata-rata **{f2(ri.tertangkap_10_p0_tertinggi, 2)}** dari 10 wilayah dengan P0 tertinggi tahun berikutnya, "
          f"dibanding **{f2(rp.tertangkap_10_p0_tertinggi, 2)}** untuk cara sederhana. Cara sederhana unggul di ukuran ini karena "
          "daftar 10 P0 tertinggi hampir tidak berubah antartahun (pada 2022–2026 isinya sama persis; lihat juga persistensi peringkat di dasbor).",
          "- Mana yang lebih baik bergantung pada tujuan rapat: menjangkau **paling banyak orang** (indeks) atau **wilayah dengan tingkat tertinggi** (P0 saja). "
          "Pilihan itu tetap milik perencana; dasbor menyediakan slider bobot.",
          "- Aturan ini tidak mengukur efektivitas program; data penerima bantuan tidak dipakai."]
    (AKAR / "preskriptif" / "saran-prioritas.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

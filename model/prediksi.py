"""
prediksi.py — lapis prediktif Lentera Jateng (TK3).

Target   : P0 (%) tiap kabupaten/kota pada Maret tahun berikutnya (satu langkah ke depan).
Data     : tabel `kemiskinan` di lentera.duckdb (jalankan etl/muat.py dulu).
Pemisahan menurut waktu, tidak diacak:
  - LATIH : tahun target 2017–2022 (35 wilayah × 6 tahun = 210 tebakan). Dipakai untuk melatih
            regresi dan MEMILIH model. Tebakan regresi di bagian ini memakai koefisien yang
            dilatih hanya dengan tahun sebelum tahun target (jendela melebar).
  - UJI   : tahun target 2023–2026 (35 × 4 = 140 tebakan; 4 dari 17 tahun data ≈ 24%). Tidak
            dilihat saat memilih model. Setiap tebakan tahun t hanya memakai data sampai t−1.
Pembanding (baseline): naif = P0 tahun ini dipakai untuk tahun depan.
Metrik   : MAE (rata-rata selisih absolut prediksi vs kenyataan), dalam poin persen.

Keluaran : tabel model_galat, model_ringkas, model_per_wilayah, prediksi di lentera.duckdb,
           dan model/hasil-evaluasi.md.
Jalankan dari akar repo:  python model/prediksi.py
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
DB = AKAR / "lentera.duckdb"
LATIH = range(2017, 2023)
UJI = range(2023, 2027)
TAHUN_REG_AWAL = 2013          # regresi butuh dua perubahan sebelumnya (data mulai 2010)


# ------------------------------------------------------------------ model sederhana
def m_naif(s):            # pembanding: nilai terakhir
    return s[-1]


def m_drift5(s):          # tambah rata-rata perubahan 5 tahun terakhir
    return s[-1] + np.mean(np.diff(s[-6:]))


def m_redam(s):           # separuh rata-rata perubahan 3 tahun terakhir
    return s[-1] + 0.5 * np.mean(np.diff(s[-4:]))


def m_loglin(s):          # tren log-linear 8 tahun terakhir
    w = np.asarray(s[-8:])
    b, a = np.polyfit(np.arange(len(w)), np.log(w), 1)
    return float(np.exp(a + b * len(w)))


LABEL = {"naif": "Naif (nilai terakhir)", "drift5": "Drift 5 tahun", "redam": "Drift teredam 3 tahun",
         "loglin": "Tren log-linear 8 tahun", "regresi": "Regresi linear (gabungan)"}


# ------------------------------------------------------------------ regresi linear gabungan
def fitur(s):
    """Fitur dari riwayat s (sampai t−1): perubahan terakhir, perubahan sebelumnya, tingkat P0 terakhir."""
    return [1.0, s[-1] - s[-2], s[-2] - s[-3], s[-1]]


def latih_regresi(P, tahun, sampai):
    """Regresi Δp0_t = b0 + b1·Δ_{t−1} + b2·Δ_{t−2} + b3·p0_{t−1}, dilatih gabungan 35 wilayah,
    hanya dengan tahun target TAHUN_REG_AWAL..sampai."""
    X, y = [], []
    for s in P.values:
        for i, t in enumerate(tahun):
            if TAHUN_REG_AWAL <= t <= sampai:
                X.append(fitur(s[:i]))
                y.append(s[i] - s[i - 1])
    beta, *_ = np.linalg.lstsq(np.array(X), np.array(y), rcond=None)
    return beta


def main():
    con = duckdb.connect(str(DB))
    kab = con.execute("""SELECT k.kode, w.nama, w.jenis, k.tahun, k.p0
                         FROM kemiskinan k JOIN wilayah w USING (kode)
                         WHERE w.jenis <> 'provinsi' ORDER BY kode, tahun""").df()
    prov = con.execute("SELECT tahun, p0 FROM kemiskinan WHERE kode = '3300' ORDER BY tahun").df()
    P = kab.pivot(index="kode", columns="tahun", values="p0")
    tahun = [int(t) for t in P.columns]
    info = kab.drop_duplicates("kode").set_index("kode")[["nama", "jenis"]]

    beta = latih_regresi(P, tahun, max(LATIH))          # koefisien untuk data uji: dari data latih saja
    # Di bagian latih, tebakan regresi untuk tahun t memakai koefisien yang dilatih sampai t−1
    # (jendela melebar), supaya MAE latih regresi sebanding dengan model lain dan tidak "melihat jawaban".
    beta_t = {t: latih_regresi(P, tahun, t - 1) for t in LATIH}
    beta_t.update({t: beta for t in UJI})
    model = {"naif": m_naif, "drift5": m_drift5, "redam": m_redam, "loglin": m_loglin,
             "regresi": None}

    baris = []
    for kode, s_all in zip(P.index, P.values):
        for i, t in enumerate(tahun):
            if t not in LATIH and t not in UJI:
                continue
            hist = s_all[:i]                              # hanya data sebelum tahun target
            for m, f in model.items():
                if m == "regresi":
                    pred = float(hist[-1] + np.dot(beta_t[t], fitur(hist)))
                else:
                    pred = float(f(hist))
                baris.append({"kode": kode, "tahun": t, "bagian": "latih" if t in LATIH else "uji",
                              "model": m, "prediksi": round(pred, 4), "aktual": float(s_all[i]),
                              "galat": round(pred - float(s_all[i]), 4)})
    g = pd.DataFrame(baris)
    g["abs"] = g.galat.abs()

    ring = g.pivot_table(index="model", columns="bagian", values="abs", aggfunc="mean").reindex(list(model))
    terpilih = ring["latih"].idxmin()                    # dipilih dari data LATIH saja
    ring = ring.reset_index().rename(columns={"latih": "mae_latih", "uji": "mae_uji"})
    ring["label"] = ring.model.map(LABEL)
    ring["terpilih"] = ring.model == terpilih

    # per wilayah pada data uji: MAE semua model, dan model mana yang lebih baik dari naif
    u = g[g.bagian == "uji"]
    pw = u.pivot_table(index="kode", columns="model", values="abs", aggfunc="mean")[list(model)]
    pw.columns = ["mae_" + c for c in pw.columns]
    pw = pw.join(info).reset_index()

    # rentang 80% dari sebaran galat LATIH model terpilih; cakupannya diuji di data UJI
    gl = g[(g.model == terpilih) & (g.bagian == "latih")].galat.to_numpy()
    q10, q90 = np.quantile(gl, [0.1, 0.9])
    gu = g[(g.model == terpilih) & (g.bagian == "uji")].galat.to_numpy()
    cakupan = float(np.mean((gu >= q10) & (gu <= q90)))

    # perkiraan tahun depan dengan semua data (regresi dilatih ulang sampai tahun terakhir)
    y1 = tahun[-1]
    if terpilih == "regresi":
        beta_all = latih_regresi(P, tahun, y1)
        f_akhir = lambda s: s[-1] + float(np.dot(beta_all, fitur(s)))
    else:
        f_akhir = model[terpilih]
    if f_akhir is None:
        raise RuntimeError("model tanpa fungsi")
    # SKENARIO = drift teredam (model dasbor versi 6 Des 2026); hanya pembanding, bukan dasar keputusan
    pred = pd.DataFrame([{"kode": k, "tahun_target": y1 + 1, "p0_pred": float(f_akhir(s)),
                          "lo": float(f_akhir(s) - q90), "hi": float(f_akhir(s) - q10), "naif": float(s[-1]),
                          "skenario_tren": float(m_redam(s))}
                         for k, s in zip(P.index, P.values)])
    ps = prov.p0.to_numpy()
    fp = float(f_akhir(ps))
    pred = pd.concat([pred, pd.DataFrame([{"kode": "3300", "tahun_target": y1 + 1, "p0_pred": fp,
                                           "lo": fp - q90, "hi": fp - q10, "naif": float(ps[-1]),
                                           "skenario_tren": float(m_redam(ps))}])])
    pred[["p0_pred", "lo", "hi", "skenario_tren"]] = pred[["p0_pred", "lo", "hi", "skenario_tren"]].round(4)

    meta = pd.DataFrame([{"terpilih": terpilih, "q10": q10, "q90": q90, "cakupan_uji": cakupan,
                          "latih_dari": min(LATIH), "latih_sampai": max(LATIH),
                          "uji_dari": min(UJI), "uji_sampai": max(UJI),
                          "b0": beta[0], "b1": beta[1], "b2": beta[2], "b3": beta[3]}])

    for nama_t, df in [("model_galat", g.drop(columns="abs")), ("model_ringkas", ring),
                       ("model_per_wilayah", pw), ("prediksi", pred), ("model_meta", meta)]:
        con.register("df_tmp", df)
        con.execute(f"CREATE OR REPLACE TABLE {nama_t} AS SELECT * FROM df_tmp")
        con.unregister("df_tmp")
    con.close()

    tulis_laporan(ring, pw, g, terpilih, q10, q90, cakupan, beta, pred, y1)
    print(ring.round(3).to_string(index=False))
    print("terpilih:", terpilih, "| cakupan uji:", round(cakupan, 3), "| q10/q90:", round(q10, 3), round(q90, 3))
    for m in model:
        if m != "naif":
            print(f"  {m}: lebih baik dari naif di {(pw['mae_' + m] < pw.mae_naif).sum()} dari 35 wilayah (uji)")


def f2(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")


def tulis_laporan(ring, pw, g, t, q10, q90, cakupan, beta, pred, y1):
    r = ring.set_index("model")
    naif_u = r.loc["naif", "mae_uji"]
    lain = [m for m in r.index if m != "naif"]
    terbaik_uji = r["mae_uji"].idxmin()
    per_th = (g[g.bagian == "uji"].groupby(["tahun", "model"]).galat.apply(lambda x: x.abs().mean())
              .unstack()[list(r.index)])
    per_jenis = pw.groupby("jenis")[["mae_" + m for m in r.index]].mean()

    L = [
        "# Hasil evaluasi model prediktif",
        "",
        "Dibuat otomatis oleh `python model/prediksi.py` dari `lentera.duckdb`. Jangan diedit tangan.",
        "Penanggung jawab: Abrar Mohammad Fathur · dicek ulang: Samuel · direview: Abrar, Dezra, Samuel",
        "",
        "## Yang diprediksi dan cara mengujinya",
        "- **Target:** P0 (% penduduk miskin) tiap kabupaten/kota pada Maret tahun berikutnya, satuan poin persen.",
        f"- **Data latih:** tahun target **{min(LATIH)}–{max(LATIH)}** (35 × 6 = 210 tebakan). Dipakai melatih regresi dan **memilih** model "
        "(aturan ditetapkan sebelum melihat data uji: MAE latih terkecil).",
        f"- **Data uji:** tahun target **{min(UJI)}–{max(UJI)}** (35 × 4 = 140 tebakan; 4 dari 17 tahun ≈ 24%). Tidak dipakai untuk memilih model.",
        "- Pemisahan **menurut waktu**, tidak diacak. Tebakan untuk tahun *t* hanya memakai data sampai *t*−1. "
        "Regresi di bagian latih memakai koefisien yang dilatih sampai *t*−1; di bagian uji memakai koefisien dari data latih saja.",
        "- **Pembanding (baseline):** naif = P0 tahun ini dipakai untuk tahun depan.",
        "- **Metrik:** MAE = rata-rata selisih absolut prediksi dengan angka BPS, dalam poin persen.",
        "",
        "## MAE semua model",
        "",
        "| Model | MAE latih 2017–2022 | MAE uji 2023–2026 | Beda MAE vs naif di uji (negatif = lebih baik) | Lebih baik dari naif di uji (wilayah) |",
        "|---|---|---|---|---|",
    ]
    for m, row in r.iterrows():
        beda = "–" if m == "naif" else f"{f2(100 * (row.mae_uji / naif_u - 1), 1)}%"
        n_w = "–" if m == "naif" else f"{int((pw['mae_' + m] < pw.mae_naif).sum())} dari 35"
        tanda = " ★ dipakai" if m == t else ""
        L.append(f"| {LABEL[m]}{tanda} | {f2(row.mae_latih)} | {f2(row.mae_uji)} | {beda} | {n_w} |")
    L += ["", "## Kesimpulan", ""]
    if t == "naif":
        L += [f"- **Aturan pemilihan memilih pembanding naif.** Pada data latih 2017–2022 tidak ada model yang lebih baik daripada naif "
              f"(naif {f2(r.loc['naif', 'mae_latih'])}; model lain {', '.join(f2(r.loc[m, 'mae_latih']) for m in lain)}). "
              "Masa latih memuat penurunan serentak 2018 dan pandemi 2020–2021, saat tren lama tidak berlaku.",
              f"- **Di data uji 2023–2026 hasilnya berbalik:** {LABEL[terbaik_uji]} (MAE {f2(r.loc[terbaik_uji, 'mae_uji'])}) dan "
              f"model lain yang mengikuti tren lebih baik daripada naif ({f2(naif_u)}). Masa uji lebih tenang, sehingga tren lama kembali berguna.",
              "- **Model tidak diganti setelah melihat data uji**, karena itu sama dengan membocorkan soal ujian: angka uji akan terlalu optimistis. "
              f"Pada TK3 perkiraan resmi {y1 + 1} = naif (P0 {y1}); drift teredam hanya **skenario tren**. "
              "Sejak Tugas Besar, model aktif ditentukan aturan evaluasi ulang tiap pembaruan (`model/evaluasi-ulang.md`).",
              "- Artinya bagi perencana: untuk tahun depan, angka tahun ini adalah tebakan yang sulit dikalahkan. "
              "Lapis prediktif berguna sebagai rentang ketidakpastian dan pengingat arah, bukan angka pasti."]
    else:
        mod_u = r.loc[t, "mae_uji"]
        L.append(f"Model terpilih (**{LABEL[t]}**): MAE uji {f2(mod_u)} vs naif {f2(naif_u)} poin "
                 f"({'lebih baik' if mod_u < naif_u else 'kalah'}). Ditulis apa adanya.")
    L += ["", "## MAE per jenis wilayah (data uji)", "", "| Jenis | " + " | ".join(LABEL[m] for m in r.index) + " |",
          "|---" * (len(r) + 1) + "|"]
    for j, row in per_jenis.iterrows():
        L.append(f"| {j} | " + " | ".join(f2(row['mae_' + m]) for m in r.index) + " |")
    L += ["", "## MAE per tahun uji", "", "| Tahun | " + " | ".join(LABEL[m] for m in r.index) + " |",
          "|---" * (len(r) + 1) + "|"]
    for th, row in per_th.iterrows():
        L.append(f"| {th} | " + " | ".join(f2(row[m]) for m in r.index) + " |")
    pv = pred[pred.kode == "3300"].iloc[0]
    L += ["", "## Rentang 80%",
          f"Diambil dari persentil 10 dan 90 galat model terpilih pada data **latih** (q10 = {f2(q10)}, q90 = {f2(q90)} poin). "
          f"Pada data **uji**, {f2(100 * cakupan, 1)}% angka sebenarnya jatuh di dalam rentang ini (target 80%): rentangnya agak "
          "lebar karena masa latih penuh guncangan.", "",
          "## Koefisien regresi (dilatih dengan tahun target 2013–2022)",
          f"Δp0 = {f2(beta[0])} + ({f2(beta[1])})·Δp0(t−1) + ({f2(beta[2])})·Δp0(t−2) + ({f2(beta[3], 4)})·p0(t−1)", "",
          f"## Perkiraan provinsi {y1 + 1} dengan model pilihan TK3 (perkiraan resmi sekarang: `model/evaluasi-ulang.md`)",
          f"P0 Jawa Tengah {y1 + 1}: **{f2(pv.p0_pred, 2)}%** (rentang 80%: {f2(pv.lo, 2)}–{f2(pv.hi, 2)}). "
          f"Skenario tren (drift teredam): {f2(pv.skenario_tren, 2)}%. Perkiraan semua wilayah ada di tabel `prediksi` di database dan di dasbor.", "",
          "## Rincian per wilayah (MAE data uji, poin)", "",
          "| Wilayah | Jenis | " + " | ".join(LABEL[m] for m in r.index) + " |", "|---|---" + "|---" * len(r) + "|"]
    for _, row in pw.sort_values("mae_naif", ascending=False).iterrows():
        L.append(f"| {row.nama} | {row.jenis} | " + " | ".join(f2(row['mae_' + m]) for m in r.index) + " |")
    L += ["", "## Keterbatasan",
          "- Hanya 17 titik per wilayah; model tidak tahu kebijakan baru atau guncangan (pandemi 2020–2021, penurunan serentak 2018).",
          "- P0 kab/kota berasal dari survei sampel; selisih di bawah ±0,5 poin bisa masih dalam galat sampel.",
          "- Cek ulang manual satu angka MAE: lihat `LOG-AI.md`."]
    (AKAR / "model" / "hasil-evaluasi.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

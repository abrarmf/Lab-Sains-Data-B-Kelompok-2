"""
evaluasi_ulang.py — evaluasi ulang model prediktif setiap pembaruan data (Tugas Besar).

Dijalankan sesudah model/prediksi.py (lewat jalankan_semua.py / etl/perbarui.py).

1. Untuk setiap tahun target 2017 sampai tahun data terakhir, setiap model menebak P0 tahun itu hanya
   dengan data sampai tahun sebelumnya (regresi dilatih ulang tiap tahun dengan jendela melebar).
   Hitung MAE per tahun untuk semua model, termasuk pembanding naif.
2. Model aktif dibandingkan dengan pembanding naif dan model lain pada setiap tahun target sejak 2023
   (tahun pertama sesudah masa latih TK3). Mulai dari pilihan TK3 (model_meta.terpilih).
3. ATURAN TINDAK LANJUT (ditulis 12 Des 2026, sebelum data 2027 ada):
   bila satu model lain lebih baik dari model aktif pada DUA tahun target terakhir berturut-turut,
   model dipilih ulang dengan aturan TK3 yang sama (MAE terkecil), tetapi atas semua tahun target
   2017 sampai tahun itu. Model baru dipakai mulai tahun target berikutnya.
   Aturan ini diterapkan berurutan dari 2023; karena aturan ditulis sesudah hasil 2023–2026 terlihat,
   bukti yang benar-benar baru baru datang dari data 2027 dan seterusnya.
4. Perkiraan resmi tahun depan dibuat dengan model aktif; rentang 80% dari persentil 10–90 galat
   model aktif di semua tahun target. Tabel `prediksi` diperbarui (kolom naif dan skenario_tren tetap).

Keluaran: model/evaluasi-ulang.csv, model/evaluasi-ulang.md, tabel evaluasi_ulang, mae_tahunan,
          model_aktif, dan prediksi (diperbarui) di lentera.duckdb.
Jalankan dari akar repo:  python model/evaluasi_ulang.py
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))
from model.prediksi import LABEL, fitur, latih_regresi, m_drift5, m_loglin, m_naif, m_redam  # noqa: E402

DB = AKAR / "lentera.duckdb"
AWAL_TARGET = 2017          # sama dengan awal data latih TK3
AWAL_PANTAU = 2023          # tahun target pertama sesudah masa latih TK3
TANGGAL_ATURAN = "12 Des 2026"
FUNGSI = {"naif": m_naif, "drift5": m_drift5, "redam": m_redam, "loglin": m_loglin}
MODEL = ["naif", "drift5", "redam", "loglin", "regresi"]


def tebakan(P, tahun, kode_seri, t, beta_cache):
    """Tebakan semua model untuk tahun target t memakai data sampai t−1."""
    i = tahun.index(t)
    if t not in beta_cache:
        beta_cache[t] = latih_regresi(P, tahun, t - 1)
    out = {}
    for m in MODEL:
        if m == "regresi":
            out[m] = [float(s[i - 1] + np.dot(beta_cache[t], fitur(s[:i]))) for s in kode_seri]
        else:
            out[m] = [float(FUNGSI[m](s[:i])) for s in kode_seri]
    return out


def f2(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")


def main():
    con = duckdb.connect(str(DB))
    kab = con.execute("""SELECT k.kode, k.tahun, k.p0 FROM kemiskinan k JOIN wilayah w USING (kode)
                         WHERE w.jenis <> 'provinsi' ORDER BY kode, tahun""").df()
    prov = con.execute("SELECT tahun, p0 FROM kemiskinan WHERE kode = '3300' ORDER BY tahun").df()
    awal = str(con.execute("SELECT terpilih FROM model_meta").fetchone()[0])
    P = kab.pivot(index="kode", columns="tahun", values="p0")
    tahun = [int(t) for t in P.columns]
    seri = list(P.values)
    y_akhir = tahun[-1]

    # ---- 1. galat semua model, semua tahun target
    beta_cache, baris = {}, []
    for t in range(AWAL_TARGET, y_akhir + 1):
        tb = tebakan(P, tahun, seri, t, beta_cache)
        akt = P[t].to_numpy()
        for m in MODEL:
            for kode, p, a in zip(P.index, tb[m], akt):
                baris.append({"tahun": t, "model": m, "kode": kode, "prediksi": p, "aktual": float(a), "galat": p - float(a)})
    g = pd.DataFrame(baris)
    g["abs"] = g.galat.abs()
    mae = g.pivot_table(index="tahun", columns="model", values="abs", aggfunc="mean")[MODEL]

    # ---- 2–3. pantau berurutan dan terapkan aturan tindak lanjut
    aktif, ev, sejak = awal, [], AWAL_TARGET
    for t in range(AWAL_PANTAU, y_akhir + 1):
        r = mae.loc[t]
        lebih_baik = [m for m in MODEL if m != aktif and r[m] < r[aktif]]
        beruntun = [m for m in lebih_baik if t - 1 in mae.index and mae.loc[t - 1, m] < mae.loc[t - 1, aktif]]
        tindakan, berikut = "", aktif
        if t - 1 >= AWAL_PANTAU and beruntun:
            gabungan = mae.loc[AWAL_TARGET:t].mean()
            pilihan = gabungan.idxmin()
            if pilihan != aktif:
                berikut, sejak = pilihan, t + 1
                tindakan = (f"{', '.join(LABEL[m] for m in beruntun)} lebih baik dari model aktif dua tahun berturut-turut "
                            f"({t - 1} dan {t}) → pilih ulang dengan MAE {AWAL_TARGET}–{t}: {LABEL[pilihan]} "
                            f"{f2(gabungan[pilihan])} vs {LABEL[aktif]} {f2(gabungan[aktif])}. Dipakai mulai tahun target {t + 1}.")
            else:
                tindakan = (f"Dua tahun berturut-turut ada model lebih baik, tetapi pilih ulang atas {AWAL_TARGET}–{t} "
                            f"tetap memilih {LABEL[aktif]}; model tidak diganti.")
        ev.append({"tahun_target": t, "n_wilayah": int(P[t].notna().sum()), "model_aktif": aktif,
                   "mae_aktif": round(float(r[aktif]), 4), "mae_naif": round(float(r["naif"]), 4),
                   "aktif_vs_naif": ("sama dengan naif" if aktif == "naif" else
                                     "lebih baik" if r[aktif] < r["naif"] else "kalah"),
                   "model_terbaik_tahun_ini": r.idxmin(), "mae_terbaik": round(float(r.min()), 4),
                   **{f"mae_{m}": round(float(r[m]), 4) for m in MODEL},
                   "tindakan": tindakan})
        aktif = berikut
    ev = pd.DataFrame(ev)

    # ---- 4. perkiraan resmi tahun depan dengan model aktif
    if aktif == "regresi":
        beta = latih_regresi(P, tahun, y_akhir)
        f_akhir = lambda s: float(s[-1] + np.dot(beta, fitur(s)))
    else:
        f_akhir = lambda s: float(FUNGSI[aktif](s))
    gl = g[g.model == aktif].galat.to_numpy()
    q10, q90 = np.quantile(gl, [0.1, 0.9])
    pred = con.execute("SELECT * FROM prediksi").df().set_index("kode")
    for kode, s in list(zip(P.index, seri)) + [("3300", prov.p0.to_numpy())]:
        f = f_akhir(s)
        pred.loc[kode, ["p0_pred", "lo", "hi"]] = [round(f, 4), round(f - q90, 4), round(f - q10, 4)]
    pred = pred.reset_index()

    aktif_df = pd.DataFrame([{"model": aktif, "label": LABEL[aktif], "dipakai_sejak_tahun_target": sejak,
                              "model_tk3": awal, "q10": q10, "q90": q90, "tahun_target_berikut": y_akhir + 1,
                              "aturan_ditulis": TANGGAL_ATURAN}])
    mae_long = mae.reset_index().melt(id_vars="tahun", var_name="model", value_name="mae")
    for nama_t, df in [("evaluasi_ulang", ev), ("mae_tahunan", mae_long), ("model_aktif", aktif_df), ("prediksi", pred)]:
        con.register("df_tmp", df)
        con.execute(f"CREATE OR REPLACE TABLE {nama_t} AS SELECT * FROM df_tmp")
        con.unregister("df_tmp")
    con.close()

    ev.to_csv(AKAR / "model" / "evaluasi-ulang.csv", index=False, lineterminator="\n", float_format="%.4f")
    tulis_md(ev, mae, aktif, awal, q10, q90, pred, y_akhir)
    print(ev[["tahun_target", "model_aktif", "mae_aktif", "mae_naif", "aktif_vs_naif", "tindakan"]].to_string(index=False))
    pv = pred[pred.kode == "3300"].iloc[0]
    print(f"model aktif: {aktif} | prov {y_akhir + 1}: {pv.p0_pred:.2f} ({pv.lo:.2f}–{pv.hi:.2f}) | q10/q90 {q10:.3f}/{q90:.3f}")


def tulis_md(ev, mae, aktif, awal, q10, q90, pred, y_akhir):
    pv = pred[pred.kode == "3300"].iloc[0]
    L = ["# Evaluasi ulang model prediktif", "",
         "Dibuat otomatis oleh `python model/evaluasi_ulang.py` setiap pembaruan data. Jangan diedit tangan.",
         "Penanggung jawab: Abrar Mohammad Fathur · direview: Abrar, Dezra, Samuel", "",
         "## Cara kerja",
         f"- Setiap tahun target {AWAL_TARGET}–{y_akhir}, kelima model menebak P0 35 kab/kota hanya dengan data sampai tahun sebelumnya "
         "(regresi dilatih ulang tiap tahun). MAE = rata-rata selisih absolut dengan angka BPS (poin persen).",
         f"- Model aktif dipantau mulai tahun target {AWAL_PANTAU}, berawal dari pilihan TK3: **{LABEL[awal]}**.",
         f"- **Aturan tindak lanjut** (ditulis {TANGGAL_ATURAN}): bila satu model lain lebih baik dari model aktif pada dua tahun "
         f"target terakhir berturut-turut, model dipilih ulang dengan MAE terkecil atas semua tahun target {AWAL_TARGET} sampai tahun itu, "
         "lalu dipakai mulai tahun target berikutnya.",
         "- Aturan ditulis sesudah hasil 2023–2026 terlihat. Penerapan mundur di bawah ini menunjukkan apa yang akan terjadi bila "
         "aturan sudah berlaku sejak 2023; bukti yang benar-benar baru datang dari data 2027 (rilis BPS sekitar Oktober 2027).", "",
         "## Hasil per tahun target", "",
         "| Tahun target | Model aktif | MAE model aktif | MAE naif | Model aktif vs naif | Terbaik tahun itu | Tindakan |",
         "|---|---|---|---|---|---|---|"]
    for _, r in ev.iterrows():
        L.append(f"| {r.tahun_target} | {LABEL[r.model_aktif]} | {f2(r.mae_aktif)} | {f2(r.mae_naif)} | {r.aktif_vs_naif} | "
                 f"{LABEL[r.model_terbaik_tahun_ini]} ({f2(r.mae_terbaik)}) | {r.tindakan or '–'} |")
    L += ["", f"## MAE semua model per tahun target ({AWAL_TARGET}–{y_akhir})", "",
          "| Tahun | " + " | ".join(LABEL[m] for m in MODEL) + " |", "|---" * (len(MODEL) + 1) + "|"]
    for t, r in mae.iterrows():
        L.append(f"| {t} | " + " | ".join(f2(r[m]) for m in MODEL) + " |")
    rata = mae.mean()
    L.append(f"| **rata-rata** | " + " | ".join(f"**{f2(rata[m])}**" for m in MODEL) + " |")
    L += ["", f"## Model aktif sekarang: {LABEL[aktif]}",
          f"Perkiraan P0 Jawa Tengah {y_akhir + 1}: **{f2(pv.p0_pred, 2)}%** (rentang 80%: {f2(pv.lo, 2)}–{f2(pv.hi, 2)}; "
          f"dari persentil 10/90 galat model aktif {AWAL_TARGET}–{y_akhir}: {f2(q10)} / {f2(q90)} poin). "
          f"Angka {y_akhir}: {f2(pv.naif, 2)}%. Perkiraan semua wilayah ada di tabel `prediksi` dan di dasbor.", "",
          "## Yang dilakukan bila model melemah",
          f"- Setiap rilis BPS baru, baris tahun target baru muncul di tabel ini dan di dasbor (halaman Prediktif).",
          "- Bila model aktif kalah dari naif pada tahun terbaru, memo keputusan menyebutnya dan menyarankan perencana memakai angka tahun "
          "terakhir (naif) sebagai pegangan untuk tahun itu.",
          "- Hasil TK3 (pemilihan dari data latih 2017–2022, nilai uji 2023–2026) tetap di `model/hasil-evaluasi.md` dan tidak diubah."]
    (AKAR / "model" / "evaluasi-ulang.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

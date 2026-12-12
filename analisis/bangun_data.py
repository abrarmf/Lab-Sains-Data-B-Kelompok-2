"""
bangun_data.py — Lentera Jateng
Membaca database lentera.duckdb (hasil etl/muat.py, model/prediksi.py, model/evaluasi_ulang.py,
preskriptif/prioritas.py), peta di data/peta/, dan log/pembaruan.csv (log pembaruan terjadwal),
lalu menulis dasbor/data.json (dipakai dasbor/index.html).
Semua angka dasbor berasal dari query ke database; tidak ada angka yang diketik di sini.

Jalankan dari akar repo (atau cukup: python jalankan_semua.py):  python analisis/bangun_data.py
Butuh: pandas, numpy, scipy, duckdb.
"""
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))
from preskriptif.prioritas import ARAH, BOBOT  # noqa: E402  (bobot awal yang sama dengan skrip preskriptif)

KELUAR = AKAR / "dasbor" / "data.json"
con = duckdb.connect(str(AKAR / "lentera.duckdb"), read_only=True)
q = lambda sql: con.execute(sql).df()

pov = q("""SELECT k.tahun, k.kode, w.nama AS wilayah, k.garis_kemiskinan, k.jumlah_miskin_ribu, k.p0
           FROM kemiskinan k JOIN wilayah w USING (kode) ORDER BY k.tahun, k.kode""")
tpt = q("SELECT tahun, kode, tpt FROM tpt ORDER BY tahun, kode")
rls = q("SELECT tahun, kode, rls FROM rls ORDER BY tahun, kode")
peta = json.loads((AKAR / "data" / "peta" / "jateng_kabkota.geojson").read_text(encoding="utf-8"))

PROV = "3300"
TAHUN_AKHIR = int(pov.tahun.max())  # 2026
kab = pov[pov.kode != PROV].copy()
prov = pov[pov.kode == PROV].sort_values("tahun")
nama = kab.drop_duplicates("kode").set_index("kode")["wilayah"].to_dict()
kodes = sorted(nama)
jenis = {k: ("kota" if nama[k].startswith("Kota") else "kabupaten") for k in kodes}
P = kab.pivot(index="kode", columns="tahun", values="p0")          # 35 x 17
J = kab.pivot(index="kode", columns="tahun", values="jumlah_miskin_ribu")
G = kab.pivot(index="kode", columns="tahun", values="garis_kemiskinan")
T = tpt[tpt.kode != PROV].pivot(index="kode", columns="tahun", values="tpt")
R = rls[rls.kode != PROV].pivot(index="kode", columns="tahun", values="rls")
tahun = [int(t) for t in P.columns]


def r2(x, n=2):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), n)


# ---------------------------------------------------------------- 1. DESKRIPTIF
y0, y1 = tahun[0], TAHUN_AKHIR
p_now = P[y1]
deskriptif = {
    "prov_seri": [{"tahun": int(r.tahun), "p0": r.p0, "jumlah": r.jumlah_miskin_ribu,
                   "gk": r.garis_kemiskinan} for r in prov.itertuples()],
    "ringkas": {
        "tahun": y1,
        "p0_prov": float(prov.p0.iloc[-1]),
        "p0_prov_awal": float(prov.p0.iloc[0]),
        "jumlah_prov": float(prov.jumlah_miskin_ribu.iloc[-1]),
        "jumlah_prov_awal": float(prov.jumlah_miskin_ribu.iloc[0]),
        "gk_prov": float(prov.garis_kemiskinan.iloc[-1]),
        "gk_prov_awal": float(prov.garis_kemiskinan.iloc[0]),
        "median": r2(p_now.median()), "rata": r2(p_now.mean()), "sd": r2(p_now.std()),
        "min_kode": p_now.idxmin(), "max_kode": p_now.idxmax(),
        "di_atas_prov": int((p_now > prov.p0.iloc[-1]).sum()),
        "rata_kab": r2(p_now[[k for k in kodes if jenis[k] == "kabupaten"]].mean()),
        "rata_kota": r2(p_now[[k for k in kodes if jenis[k] == "kota"]].mean()),
    },
}

# ---------------------------------------------------------------- 2. DIAGNOSTIK
TD = int(max(set(P.columns) & set(T.columns) & set(R.columns)))  # tahun terakhir yang punya P0, TPT, dan RLS sekaligus
x = pd.DataFrame({"p0": P[TD], "rls": R[TD], "tpt": T[TD], "gk": G[TD] / 1000}).dropna()


def korelasi(a, b):
    pr, pp = stats.pearsonr(x[a], x[b])
    sr, sp = stats.spearmanr(x[a], x[b])
    slope, intercept = np.polyfit(x[b], x[a], 1)
    return {"r": r2(pr, 3), "p": float(f"{pp:.2g}"), "rho": r2(sr, 3), "p_rho": float(f"{sp:.2g}"),
            "slope": r2(slope, 3), "intercept": r2(intercept, 3), "n": len(x)}


def ols(ycol, xcols):
    X = np.column_stack([np.ones(len(x))] + [x[c] for c in xcols])
    yv = x[ycol].to_numpy()
    beta, *_ = np.linalg.lstsq(X, yv, rcond=None)
    res = yv - X @ beta
    n, k = X.shape
    s2 = res @ res / (n - k)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    t = beta / se
    p = 2 * stats.t.sf(np.abs(t), n - k)
    r2_ = 1 - res @ res / ((yv - yv.mean()) @ (yv - yv.mean()))
    names = ["konstanta"] + xcols
    return {"koef": [{"var": nm, "b": r2(b, 3), "se": r2(s, 3), "p": float(f"{pv:.2g}")}
                     for nm, b, s, pv in zip(names, beta, se, p)],
            "r2": r2(r2_, 3), "n": int(n)}


# guncangan COVID: perubahan P0 2019->2021 vs perubahan TPT 2019->2020
syok = pd.DataFrame({"d_p0": P[2021] - P[2019], "d_tpt": T[2020] - T[2019]})
sr_, sp_ = stats.pearsonr(syok.d_tpt, syok.d_p0)
persist_rho, persist_p = stats.spearmanr(P[y0], P[y1])
diagnostik = {
    "tahun": TD,
    "titik": [{"kode": k, "p0": r2(x.loc[k, "p0"]), "rls": r2(x.loc[k, "rls"]),
               "tpt": r2(x.loc[k, "tpt"]), "gk": r2(x.loc[k, "gk"], 1)} for k in x.index],
    "kor": {"rls": korelasi("p0", "rls"), "tpt": korelasi("p0", "tpt"), "gk": korelasi("p0", "gk")},
    "ols": ols("p0", ["rls", "tpt"]),
    "syok": {"titik": [{"kode": k, "d_tpt": r2(syok.loc[k, "d_tpt"]), "d_p0": r2(syok.loc[k, "d_p0"])}
                       for k in syok.index],
             "r": r2(sr_, 3), "p": float(f"{sp_:.2g}"),
             "naik_p0": int((syok.d_p0 > 0).sum())},
    "persisten": {"rho": r2(persist_rho, 3), "p": float(f"{persist_p:.2g}"),
                  "top5_awal": list(P[y0].sort_values(ascending=False).index[:5]),
                  "top5_akhir": list(P[y1].sort_values(ascending=False).index[:5])},
}

# ---------------------------------------------------------------- 3. PREDIKTIF
# Dari tabel model/prediksi.py: pemisahan latih 2017–2022 / uji 2023–2026, model dipilih dari MAE latih.
ring = q("SELECT * FROM model_ringkas").set_index("model")
meta = q("SELECT * FROM model_meta").iloc[0]
terbaik = str(meta.terpilih)
gal = q("SELECT model, tahun, bagian, abs(galat) AS a FROM model_galat")
mae_tahun = {m: {int(t): r2(v, 3) for t, v in d.groupby("tahun").a.mean().items()} for m, d in gal.groupby("model")}
pr_tab = q("SELECT * FROM prediksi").set_index("kode")
pred = {k: {"p0_pred": r2(pr_tab.loc[k, "p0_pred"]), "lo": r2(pr_tab.loc[k, "lo"]), "hi": r2(pr_tab.loc[k, "hi"]),
            "naif": r2(pr_tab.loc[k, "naif"]), "tren": r2(pr_tab.loc[k, "skenario_tren"])} for k in kodes}
pw = q("SELECT * FROM model_per_wilayah")
prediktif = {
    "target": y1 + 1, "model_terpilih": terbaik, "label": ring["label"].to_dict(),
    "urutan": list(ring.index),
    "mae": {m: r2(v, 3) for m, v in ring.mae_uji.items()},          # MAE data uji
    "mae_latih": {m: r2(v, 3) for m, v in ring.mae_latih.items()},
    "mae_tahun": mae_tahun,
    "terbaik_uji": ring.mae_uji.idxmin(),
    "menang_vs_naif": {m: int((pw["mae_" + m] < pw.mae_naif).sum()) for m in ring.index if m != "naif"},
    "n_latih": int((gal.bagian == "latih").sum() / len(ring)), "n_uji": int((gal.bagian == "uji").sum() / len(ring)),
    "latih": [int(meta.latih_dari), int(meta.latih_sampai)], "uji": [int(meta.uji_dari), int(meta.uji_sampai)],
    "interval": {"q10": r2(meta.q10, 3), "q90": r2(meta.q90, 3), "cakupan_uji": r2(meta.cakupan_uji, 3)},
    "per_wilayah": pred,
    "prov": {"p0_pred": r2(pr_tab.loc["3300", "p0_pred"]), "lo": r2(pr_tab.loc["3300", "lo"]),
             "hi": r2(pr_tab.loc["3300", "hi"]), "tren": r2(pr_tab.loc["3300", "skenario_tren"])},
}
# Evaluasi ulang (model/evaluasi_ulang.py): model aktif, MAE per tahun target, aturan tindak lanjut.
akt = q("SELECT * FROM model_aktif").iloc[0]
ev = q("SELECT * FROM evaluasi_ulang ORDER BY tahun_target")
mt = q("SELECT * FROM mae_tahunan")
prediktif.update({
    "aktif": {"model": str(akt.model), "sejak": int(akt.dipakai_sejak_tahun_target), "model_tk3": str(akt.model_tk3),
              "aturan_ditulis": str(akt.aturan_ditulis)},
    "interval": {"q10": r2(akt.q10, 3), "q90": r2(akt.q90, 3), "cakupan_uji_tk3": r2(meta.cakupan_uji, 3)},
    "mae_tahunan": {m: {int(t): r2(v, 3) for t, v in zip(d.tahun, d.mae)} for m, d in mt.groupby("model")},
    "evaluasi_ulang": [{"tahun": int(r.tahun_target), "aktif": r.model_aktif, "mae_aktif": r2(r.mae_aktif, 3),
                        "mae_naif": r2(r.mae_naif, 3), "hasil": r.aktif_vs_naif, "terbaik": r.model_terbaik_tahun_ini,
                        "mae_terbaik": r2(r.mae_terbaik, 3), "tindakan": r.tindakan or ""} for r in ev.itertuples()],
})

# ---------------------------------------------------------------- LOG PEMBARUAN (etl/perbarui.py)
f_log = AKAR / "log" / "pembaruan.csv"
lg = pd.read_csv(f_log, dtype=str, keep_default_na=False) if f_log.exists() else pd.DataFrame()
pembaruan = {"jumlah": int(len(lg)),
             "peringatan": int(lg.status.str.startswith("PERINGATAN").sum()) if len(lg) else 0,
             "baris": [{"waktu": r.waktu_wib, "pemicu": r.pemicu, "baru": int(r.baris_baru), "berubah": int(r.nilai_berubah),
                        "mae": r.mae_model_aktif, "status": r.status, "tindakan": r.tindakan}
                       for r in lg.iloc[::-1].head(12).itertuples()] if len(lg) else []}

# ---------------------------------------------------------------- 4. PRESKRIPTIF
# Bahan indeks dari tabel saran_prioritas (preskriptif/prioritas.py); bobotnya diatur pengguna di dasbor.
sp = q("SELECT * FROM saran_prioritas").set_index("kode")
up = q("SELECT * FROM uji_preskriptif")
tpt_th = int(con.execute("SELECT MAX(tahun) FROM tpt").fetchone()[0])
preskriptif = {
    "bahan": {k: {c: r2(sp.loc[k, c], 3) for c in BOBOT} for k in kodes},
    "arah": ARAH, "bobot_awal": BOBOT,
    "tahun": {"p0": y1, "jumlah": y1, "laju": f"{y1-5}–{y1}", "pred": y1 + 1, "rls": y1, "tpt": tpt_th},
    "uji": {a: {"cakupan": r2(d.cakupan_penduduk_miskin_persen.mean(), 1),
                "tertangkap": r2(d.tertangkap_10_p0_tertinggi.mean(), 2)} for a, d in up.groupby("aturan")},
    "uji_tahun": [int(up.tahun_asal.min()), int(up.tahun_asal.max())],
}

# ---------------------------------------------------------------- wilayah & seri
wilayah = {k: {"nama": nama[k], "jenis": jenis[k],
               "p0": [r2(v) for v in P.loc[k]], "jumlah": [r2(v) for v in J.loc[k]],
               "gk": [r2(v, 0) for v in G.loc[k]],
               "tpt": {int(t): r2(v) for t, v in T.loc[k].dropna().items()},
               "rls": {int(t): r2(v) for t, v in R.loc[k].dropna().items()}} for k in kodes}

out = {
    "dibangun": pd.Timestamp.today().strftime("%Y-%m-%d"), "sumber": "lentera.duckdb",
    "tahun": tahun, "wilayah": wilayah, "peta": peta,
    "deskriptif": deskriptif, "diagnostik": diagnostik,
    "prediktif": prediktif, "preskriptif": preskriptif, "pembaruan": pembaruan,
}
KELUAR.parent.mkdir(exist_ok=True)
KELUAR.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print("tulis", KELUAR, KELUAR.stat().st_size, "byte")
print("MAE uji:", prediktif["mae"], "| latih:", prediktif["mae_latih"], "| terpilih:", terbaik)
print("interval", prediktif["interval"], "prov", prediktif["prov"], "| model aktif:", prediktif["aktif"])
print("log pembaruan:", pembaruan["jumlah"], "baris,", pembaruan["peringatan"], "peringatan")
print("uji preskriptif", preskriptif["uji"])
print("kor", {k: (v["r"], v["p"]) for k, v in diagnostik["kor"].items()})
print("ols", diagnostik["ols"])
print("syok r", diagnostik["syok"]["r"], diagnostik["syok"]["p"], "naik", diagnostik["syok"]["naik_p0"])
print("persisten", diagnostik["persisten"])
print("ringkas", deskriptif["ringkas"])

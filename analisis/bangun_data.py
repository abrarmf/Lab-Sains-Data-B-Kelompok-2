"""
bangun_data.py — Lentera Jateng
Membaca data BPS di data/bersih/ dan peta di data/peta/, menghitung empat lapis analitik,
lalu menulis dasbor/data.json (dipakai dasbor/index.html).

Jalankan dari akar repo:  python3 analisis/bangun_data.py
Butuh: pandas, numpy, scipy.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

AKAR = Path(__file__).resolve().parents[1]
BERSIH = AKAR / "data" / "bersih"
KELUAR = AKAR / "dasbor" / "data.json"

pov = pd.read_csv(BERSIH / "kemiskinan_kabkota_2010_2026.csv", dtype={"kode": str})
tpt = pd.read_csv(BERSIH / "tpt_kabkota.csv", dtype={"kode": str})
rls = pd.read_csv(BERSIH / "rls_kabkota.csv", dtype={"kode": str})
peta = json.loads((AKAR / "data" / "peta" / "jateng_kabkota.geojson").read_text())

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
TD = 2025  # tahun terakhir yang punya P0, TPT, dan RLS sekaligus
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
# Backtest rolling-origin, satu langkah ke depan. Asal 2016..2025 -> target 2017..2026.


def m_naif(s):            # nilai tahun ini dipakai untuk tahun depan
    return s[-1]


def m_drift5(s):          # tambah rata-rata perubahan 5 tahun terakhir
    return s[-1] + np.mean(np.diff(s[-6:]))


def m_redam(s):           # perubahan rata-rata 3 tahun, diredam separuh
    return s[-1] + 0.5 * np.mean(np.diff(s[-4:]))


def m_loglin(s):          # tren log-linear 8 tahun terakhir
    w = np.array(s[-8:])
    tt = np.arange(len(w))
    b, a = np.polyfit(tt, np.log(w), 1)
    return float(np.exp(a + b * len(w)))


MODEL = {"naif": m_naif, "drift5": m_drift5, "redam": m_redam, "loglin": m_loglin}
LABEL = {"naif": "Naif (nilai terakhir)", "drift5": "Drift 5 tahun",
         "redam": "Drift teredam 3 tahun", "loglin": "Tren log-linear 8 tahun"}
err = {m: [] for m in MODEL}
for k in kodes:
    s_all = P.loc[k].to_numpy()
    for i, t in enumerate(tahun):
        if t < 2017:
            continue
        hist = s_all[:i]
        for m, f in MODEL.items():
            err[m].append({"kode": k, "tahun": t, "e": float(f(hist) - s_all[i])})
mae = {m: r2(np.mean([abs(e["e"]) for e in v]), 3) for m, v in err.items()}
mae_noncovid = {m: r2(np.mean([abs(e["e"]) for e in v if e["tahun"] not in (2020, 2021)]), 3)
                for m, v in err.items()}
mae_tahun = {m: {t: r2(np.mean([abs(e["e"]) for e in v if e["tahun"] == t]), 3)
                 for t in range(2017, y1 + 1)} for m, v in err.items()}
terbaik = min(mae, key=mae.get)
res = np.array([e["e"] for e in err[terbaik]])
q_lo, q_hi = np.quantile(res, [0.1, 0.9])   # galat = prediksi - aktual
cakupan = float(np.mean((res - q_lo >= 0) & (res - q_hi <= 0)))
pred = {}
for k in kodes:
    s_all = P.loc[k].to_numpy()
    f = MODEL[terbaik](s_all)
    pred[k] = {"p0_pred": r2(f), "lo": r2(f - q_hi), "hi": r2(f - q_lo),
               "naif": r2(s_all[-1])}
prov_s = prov.p0.to_numpy()
pf = MODEL[terbaik](prov_s)
prediktif = {
    "target": y1 + 1, "model_terpilih": terbaik, "label": LABEL,
    "mae": mae, "mae_noncovid": mae_noncovid, "mae_tahun": mae_tahun,
    "n_uji": len(err[terbaik]),
    "perbaikan_vs_naif_persen": r2(100 * (1 - mae[terbaik] / mae["naif"]), 1),
    "interval": {"q10": r2(q_lo, 3), "q90": r2(q_hi, 3), "cakupan_backtest": r2(cakupan, 3)},
    "per_wilayah": pred,
    "prov": {"p0_pred": r2(pf), "lo": r2(pf - q_hi), "hi": r2(pf - q_lo)},
}

# ---------------------------------------------------------------- 4. PRESKRIPTIF
# Bahan indeks prioritas; bobotnya diatur pengguna di dasbor (default di bawah).
laju = (P[y1] - P[y1 - 5]) / 5            # perubahan rata-rata per tahun 2021->2026 (negatif = turun)
bahan = pd.DataFrame({
    "p0": P[y1], "jumlah": J[y1], "laju": laju,
    "pred": pd.Series({k: pred[k]["p0_pred"] for k in kodes}),
    "rls": R[y1], "tpt": T[2025],
})
preskriptif = {
    "bahan": {k: {c: r2(bahan.loc[k, c], 3) for c in bahan.columns} for k in kodes},
    "arah": {"p0": 1, "jumlah": 1, "laju": 1, "pred": 1, "rls": -1, "tpt": 1},
    "bobot_awal": {"p0": 30, "jumlah": 25, "laju": 15, "pred": 10, "rls": 10, "tpt": 10},
    "tahun": {"p0": y1, "jumlah": y1, "laju": f"{y1-5}–{y1}", "pred": y1 + 1, "rls": y1, "tpt": 2025},
}

# ---------------------------------------------------------------- wilayah & seri
wilayah = {k: {"nama": nama[k], "jenis": jenis[k],
               "p0": [r2(v) for v in P.loc[k]], "jumlah": [r2(v) for v in J.loc[k]],
               "gk": [r2(v, 0) for v in G.loc[k]],
               "tpt": {int(t): r2(v) for t, v in T.loc[k].dropna().items()},
               "rls": {int(t): r2(v) for t, v in R.loc[k].dropna().items()}} for k in kodes}

out = {
    "dibangun": pd.Timestamp.today().strftime("%Y-%m-%d"),
    "tahun": tahun, "wilayah": wilayah, "peta": peta,
    "deskriptif": deskriptif, "diagnostik": diagnostik,
    "prediktif": prediktif, "preskriptif": preskriptif,
}
KELUAR.parent.mkdir(exist_ok=True)
KELUAR.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print("tulis", KELUAR, KELUAR.stat().st_size, "byte")
print("MAE:", mae, "| non-COVID:", mae_noncovid, "| terpilih:", terbaik)
print("interval", prediktif["interval"], "prov 2027", prediktif["prov"])
print("kor", {k: (v["r"], v["p"]) for k, v in diagnostik["kor"].items()})
print("ols", diagnostik["ols"])
print("syok r", diagnostik["syok"]["r"], diagnostik["syok"]["p"], "naik", diagnostik["syok"]["naik_p0"])
print("persisten", diagnostik["persisten"])
print("ringkas", deskriptif["ringkas"])

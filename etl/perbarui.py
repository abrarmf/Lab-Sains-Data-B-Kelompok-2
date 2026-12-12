"""
perbarui.py — pembaruan data terjadwal Lentera Jateng (Tugas Besar).

Dijalankan tiap Senin 06.00 WIB oleh GitHub Actions (.github/workflows/perbarui.yml),
atau manual:  python etl/perbarui.py

Urutan:
 1. AMBIL   tiga tabel BPS Provinsi Jawa Tengah (kemiskinan, TPT, RLS) langsung dari halaman tabelnya.
            Halaman itu memuat angka tahun terbaru di dalam HTML, jadi tidak perlu kunci API.
            Ditambah CSV yang ditaruh anggota di data/masuk/ (nama diawali kemiskinan_, tpt_, atau rls_).
 2. BANDING dengan data/bersih/: baris baru (pasangan tahun–wilayah yang belum ada) dan nilai yang berubah
            (revisi BPS). Baris yang sama persis diabaikan.
 3. CEK MUTU data gabungan di database percobaan (sql/mutu.sql dari TK2). Batas (alasannya di README):
            baris ganda 0, nilai di luar rentang 0, ejaan nama berbeda 0, kode tanpa pasangan 0,
            lonjakan P0 > 3 poin baru 0, nilai kosong paling banyak 2% dari baris yang masuk,
            dan tahun baru harus lengkap 36 wilayah (35 kab/kota + provinsi).
            Bila batas dilanggar: BERHENTI, data/bersih/ tidak diubah, log mencatat PERINGATAN.
 4. MUAT    data gabungan ditulis ke data/bersih/, berkas data/masuk/ dipindah ke data/masuk/arsip/.
 5. BANGUN ULANG seluruh sistem (jalankan_semua.py): database, query, model, evaluasi ulang,
            preskriptif, dasbor.
 6. LOG     satu baris di log/pembaruan.csv dan log/pembaruan.md; status terakhir di log/status-terakhir.txt.

Pilihan:  --tanpa-unduh  tidak mengambil dari BPS (hanya data/masuk/), untuk uji tanpa internet.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))
from etl.muat import CSV, bangun  # noqa: E402

BERSIH = AKAR / "data" / "bersih"
MASUK = AKAR / "data" / "masuk"
LOG = AKAR / "log"
WIB = timezone(timedelta(hours=7))
UA = "Mozilla/5.0 (compatible; lentera-jateng-pembaruan/1.0)"
BATAS_KOSONG = 0.02          # nilai kosong paling banyak 2% dari baris yang masuk

# tabel → (berkas di data/bersih, kolom nilai, halaman BPS, peta turvar BPS → kolom)
TABEL = {
    "kemiskinan": dict(
        berkas=CSV["stg_kemiskinan"], nilai=["garis_kemiskinan", "jumlah_miskin_ribu", "p0"], nama=True,
        url="https://jateng.bps.go.id/id/statistics-table/2/MzQjMg==/kemiskinan-menurut-kabupaten-kota-di-provinsi-jawa-tengah.html",
        turvar={"49": "garis_kemiskinan", "50": "jumlah_miskin_ribu", "55": "p0"}),
    "tpt": dict(
        berkas=CSV["stg_tpt"], nilai=["tpt"], nama=False,
        url="https://jateng.bps.go.id/id/statistics-table/2/NjQjMg==/tingkat-pengangguran-terbuka--tpt--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html",
        turvar={"0": "tpt"}),
    "rls": dict(
        berkas=CSV["stg_rls"], nilai=["rls"], nama=False,
        url="https://jateng.bps.go.id/id/statistics-table/2/MjQxNCMy/-indikator-strategis---ipm--rata-rata-lama-sekolah--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html",
        turvar={"0": "rls"}),
}
# pemeriksaan di sql/mutu.sql yang menghentikan pemuatan bila temuannya bertambah
CEK_HENTI = {"1": "baris ganda", "3": "nilai di luar rentang", "4": "ejaan nama berbeda",
             "6": "kode tanpa pasangan", "9": "lonjakan P0 > 3 poin"}


# ------------------------------------------------------------------ 1. ambil
def ambil_bps(url):
    """Baca isi tabel dinamis BPS dari HTML halamannya (data Next.js di self.__next_f)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    potong = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.S)
    teks = "".join(json.loads('"' + p + '"') for p in potong)
    i = teks.find('"datacontent":')
    if i < 0:
        raise ValueError("bagian datacontent tidak ditemukan di halaman (struktur situs BPS berubah?)")
    dec = json.JSONDecoder()

    def isian(kunci):
        j = teks.rfind(f'"{kunci}":', 0, i)
        return dec.raw_decode(teks, j + len(kunci) + 3)[0]

    isi = dec.raw_decode(teks, i + len('"datacontent":'))[0]
    var, vervar, turvar, tahun, turtahun = (isian(k) for k in ["var", "vervar", "turvar", "tahun", "turtahun"])
    m = re.search(r'"last_update":"([^"]+)"', teks)
    baris = []
    for vv in vervar:
        for th in tahun:
            r = {"tahun": str(int(th["label"])), "kode": str(vv["val"]),
                 "wilayah": vv["label"].split(" ", 1)[1].strip()}
            for tv in turvar:
                kunci = f'{vv["val"]}{var[0]["val"]}{tv["val"]}{th["val"]}{turtahun[0]["val"]}'
                r[str(tv["val"])] = isi.get(kunci)
            baris.append(r)
    return pd.DataFrame(baris), (m.group(1)[:10] if m else "?")


def kandidat_bps(nama, cfg):
    df, diperbarui = ambil_bps(cfg["url"])
    out = df[["tahun", "kode"] + (["wilayah"] if cfg["nama"] else [])].copy()
    for tv, kol in cfg["turvar"].items():
        out[kol] = [None if v is None else f"{float(v):.2f}" for v in df[tv]]
    th = ",".join(sorted(out.tahun.unique()))
    return out, f"{nama} {th} (BPS {diperbarui})"


def kandidat_masuk(nama, cfg):
    berkas = sorted(MASUK.glob(f"{nama}_*.csv"))
    hasil = []
    for f in berkas:
        df = pd.read_csv(f, dtype=str, keep_default_na=False).replace("", None)
        harus = ["tahun", "kode"] + (["wilayah"] if cfg["nama"] else []) + cfg["nilai"]
        if list(df.columns) != harus:
            raise ValueError(f"{f.name}: kolom {list(df.columns)} tidak sama dengan {harus}")
        hasil.append(df)
    return hasil, berkas


# ------------------------------------------------------------------ 2. banding
def angka(s):
    try:
        return round(float(str(s).replace(",", ".")), 6)
    except (TypeError, ValueError):
        return None


def gabung(lama, kand, nilai):
    """Kembalikan (data gabungan, n baru, n berubah, tahun baru). Baris kandidat yang sama persis dibuang,
    kecuali yang kuncinya ganda di dalam kiriman itu sendiri (supaya cek baris ganda bisa menangkapnya)."""
    kunci = lambda d: d.tahun.str.strip() + "|" + d.kode.str.strip().str.zfill(4)
    kand = kand.copy()
    kand["_k"] = kunci(kand)
    lama = lama.copy()
    lama["_k"] = kunci(lama)
    acuan = lama.drop_duplicates("_k").set_index("_k")
    status = []
    for _, r in kand.iterrows():
        if r._k not in acuan.index:
            status.append("baru")
        elif any(angka(r[c]) != angka(acuan.loc[r._k, c]) for c in nilai):
            status.append("berubah")
        else:
            status.append("sama")
    kand["_s"] = status
    ganda = kand._k.duplicated(keep=False)
    dipakai = kand[(kand._s != "sama") | ganda]
    hasil = pd.concat([lama[~lama._k.isin(dipakai._k)], dipakai[lama.columns.drop("_k").tolist() + ["_k"]]])
    hasil = hasil.assign(_t=hasil.tahun.astype(str).str.strip().astype(int)).sort_values(["_t", "_k"], kind="stable")
    tahun_baru = sorted(set(dipakai[dipakai._s == "baru"].tahun.str.strip()) - set(lama.tahun.str.strip()))
    return (hasil.drop(columns=["_k", "_t"]), int((dipakai._s == "baru").sum()),
            int((dipakai._s == "berubah").sum()), tahun_baru)


# ------------------------------------------------------------------ 3. cek mutu
def mutu(peta_csv, folder):
    con = bangun(folder / "uji.duckdb", cetak=False, csv=peta_csv)
    m = con.execute((AKAR / "sql" / "mutu.sql").read_text(encoding="utf-8")).df()
    dibuang = {t: con.execute(f"SELECT (SELECT COUNT(*) FROM stg_{t}) - (SELECT COUNT(*) FROM {t})").fetchone()[0]
               for t in TABEL}
    con.close()
    m["no"] = m.pemeriksaan.str.split(".").str[0]
    return m, dibuang


# ------------------------------------------------------------------ 6. log
KOLOM_LOG = ["waktu_wib", "pemicu", "sumber_dicek", "baris_baru", "nilai_berubah", "ganda", "kosong",
             "mae_model_aktif", "mae_naif", "status", "tindakan"]


def tulis_log(baris):
    LOG.mkdir(exist_ok=True)
    f = LOG / "pembaruan.csv"
    df = pd.read_csv(f, dtype=str, keep_default_na=False) if f.exists() else pd.DataFrame(columns=KOLOM_LOG)
    df = pd.concat([df, pd.DataFrame([baris])[KOLOM_LOG]], ignore_index=True)
    df.to_csv(f, index=False, lineterminator="\n")
    L = ["# Log pembaruan data", "",
         "Dibuat otomatis oleh `etl/perbarui.py` dari `log/pembaruan.csv` (satu baris per pembaruan).",
         "Jadwal: GitHub Actions tiap Senin 06.00 WIB (`.github/workflows/perbarui.yml`), atau dijalankan manual.",
         "Kolom **tindakan** diisi penanggung jawab data di `log/pembaruan.csv` setelah memeriksa setiap PERINGATAN.",
         "MAE = rata-rata selisih perkiraan P0 dengan angka BPS (poin persen) pada tahun target terbaru; "
         "rinciannya di `model/evaluasi-ulang.csv`.", "",
         "| waktu (WIB) | pemicu | sumber dicek | baris baru | nilai berubah | ganda | kosong | MAE model aktif | MAE naif | status | tindakan |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in df.iterrows():
        L.append("| " + " | ".join(str(r[c]).replace("|", "/") or "–" for c in KOLOM_LOG) + " |")
    (LOG / "pembaruan.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (LOG / "status-terakhir.txt").write_text(baris["status"] + "\n", encoding="utf-8")


def mae_terbaru():
    f = AKAR / "model" / "evaluasi-ulang.csv"
    if not f.exists():
        return "–", "–"
    e = pd.read_csv(f).iloc[-1]
    fm = lambda x: f"{x:.3f}".replace(".", ",")
    return f"{fm(e.mae_aktif)} ({e.model_aktif}, {int(e.tahun_target)})", fm(e.mae_naif)


def pemicu():
    ev = os.environ.get("GITHUB_EVENT_NAME")
    return {"schedule": "jadwal (Actions)", "workflow_dispatch": "manual (Actions)"}.get(ev, ev or "manual (lokal)")


# ------------------------------------------------------------------ utama
def main(argv):
    unduh = "--tanpa-unduh" not in argv
    waktu = datetime.now(WIB).strftime("%Y-%m-%d %H.%M")
    sumber, masalah, berkas_masuk = [], [], []
    lama, gab = {}, {}
    n_baru = n_ubah = 0
    tahun_baru = {}

    for nama, cfg in TABEL.items():
        lama[nama] = pd.read_csv(cfg["berkas"], dtype=str, keep_default_na=False)
        kand = []
        if unduh:
            try:
                k, ket = kandidat_bps(nama, cfg)
                kand.append(k)
                sumber.append(ket)
            except Exception as e:  # situs tidak bisa dibaca: catat, tetap proses data/masuk
                masalah.append(f"gagal mengambil tabel BPS {nama} ({type(e).__name__}: {e})")
        try:
            km, fm = kandidat_masuk(nama, cfg)
            kand += km
            berkas_masuk += fm
        except ValueError as e:
            masalah.append(str(e))
        # tiap kiriman (tabel BPS, lalu tiap berkas data/masuk) dibandingkan dengan hasil sebelumnya
        gab[nama], tahun_baru[nama] = lama[nama], []
        for k in kand:
            gab[nama], b, u, tb = gabung(gab[nama], k, cfg["nilai"])
            n_baru, n_ubah = n_baru + b, n_ubah + u
            tahun_baru[nama] = sorted(set(tahun_baru[nama]) | set(tb))
    sumber.append(f"data/masuk: {len(berkas_masuk)} berkas")

    # ---- cek mutu: data lama vs data gabungan, di database percobaan
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        peta_lama = {f"stg_{n}": TABEL[n]["berkas"] for n in TABEL}
        peta_gab = {}
        for n, df in gab.items():
            p = tmp / f"{n}.csv"
            df.to_csv(p, index=False, lineterminator="\n")
            peta_gab[f"stg_{n}"] = p
        (tmp / "a").mkdir()
        (tmp / "b").mkdir()
        m_lama, _ = mutu(peta_lama, tmp / "a")
        m_gab, dibuang = mutu(peta_gab, tmp / "b")
    banding = m_gab.merge(m_lama[["tabel", "pemeriksaan", "n"]], on=["tabel", "pemeriksaan"], suffixes=("", "_lama"))
    banding["tambah"] = banding.n - banding.n_lama
    for _, r in banding[banding.no.isin(list(CEK_HENTI)) & (banding.tambah > 0)].iterrows():
        masalah.append(f"{int(r.tambah)} {CEK_HENTI[r.no]} di tabel {r.tabel}")
    n_masuk = max(1, n_baru + n_ubah)
    for _, r in banding[(banding.no == "2") & (banding.tambah > 0)].iterrows():
        if r.tambah / n_masuk > BATAS_KOSONG:
            masalah.append(f"{int(r.tambah)} nilai kosong di tabel {r.tabel} (> {BATAS_KOSONG:.0%} dari {n_masuk} baris masuk)")
    for n, tb in tahun_baru.items():
        for t in tb:
            ada = gab[n][gab[n].tahun.str.strip() == t].kode.str.strip().nunique()
            if ada != 36:
                masalah.append(f"tahun {t} di tabel {n} hanya {ada} dari 36 wilayah")
    ganda = int(banding[banding.no == "1"].tambah.clip(lower=0).sum())
    kosong = int(banding[banding.no == "2"].tambah.clip(lower=0).sum())

    baris = {"waktu_wib": waktu, "pemicu": pemicu(), "sumber_dicek": "; ".join(sumber),
             "baris_baru": n_baru, "nilai_berubah": n_ubah, "ganda": ganda, "kosong": kosong,
             "mae_model_aktif": "–", "mae_naif": "–", "tindakan": ""}

    if masalah:
        baris["status"] = "PERINGATAN: " + "; ".join(masalah) + ". Data tidak dimuat."
        tulis_log(baris)
        print(baris["status"])
        return

    # ---- muat
    if n_baru or n_ubah:
        for n, df in gab.items():
            df.to_csv(TABEL[n]["berkas"], index=False, lineterminator="\n")
    if berkas_masuk:
        arsip = MASUK / "arsip"
        arsip.mkdir(exist_ok=True)
        for f in berkas_masuk:
            shutil.move(str(f), arsip / f"{waktu[:10]}_{f.name}")

    # ---- bangun ulang seluruh sistem
    subprocess.run([sys.executable, str(AKAR / "jalankan_semua.py")], cwd=AKAR, check=True)

    baris["mae_model_aktif"], baris["mae_naif"] = mae_terbaru()
    dibuang_n = sum(dibuang.values())
    if n_baru or n_ubah:
        ket = f"OK, {n_baru} baris baru dan {n_ubah} nilai berubah dimuat"
        if any(tahun_baru.values()):
            ket += " (tahun baru: " + ", ".join(f"{n} {', '.join(t)}" for n, t in tahun_baru.items() if t) + ")"
    else:
        ket = "OK, tidak ada data baru; database, model, dan dasbor dibangun ulang"
    if dibuang_n:
        ket += f"; {dibuang_n} baris dibuang saat pembersihan"
    baris["status"] = ket
    tulis_log(baris)
    print(ket)


if __name__ == "__main__":
    main(sys.argv[1:])

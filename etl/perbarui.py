"""
perbarui.py — pembaruan data terjadwal Lentera Jateng (Tugas Besar).

Dijalankan tiap Senin 06.00 WIB oleh GitHub Actions (.github/workflows/perbarui.yml),
atau manual:  python etl/perbarui.py

Urutan:
 1. AMBIL   tiga tabel BPS Provinsi Jawa Tengah (kemiskinan, TPT, RLS), tahun terakhir di data/bersih/ dan tahun
            sesudahnya. Bila variabel lingkungan BPS_KUNCI_API ada (GitHub: secret BPS_KUNCI_API), dipakai
            WebAPI resmi BPS. Bila tidak, dibaca dari halaman tabel BPS (angka tahun terbaru tertanam di HTML);
            cara ini berjalan dari laptop, tetapi dari server GitHub ditolak perlindungan bot situs BPS (403),
            dan penolakan itu tidak diakali.
            Ditambah CSV yang ditaruh anggota di data/masuk/ (nama diawali kemiskinan_, tpt_, atau rls_).
 2. BANDING dengan data/bersih/: baris baru (pasangan tahun–wilayah yang belum ada) dan nilai yang berubah
            (revisi BPS). Baris yang sama persis diabaikan.
 3. CEK MUTU data gabungan di database percobaan (sql/mutu.sql dari TK2). Batas (alasannya di README):
            baris ganda 0, nilai di luar rentang 0, ejaan nama berbeda 0, kode tanpa pasangan 0,
            lonjakan P0 > 3 poin baru 0, nilai kosong paling banyak 2% dari baris yang masuk,
            dan tahun baru harus lengkap 36 wilayah (35 kab/kota + provinsi).
            Bila batas dilanggar: BERHENTI, data/bersih/ tidak diubah, log mencatat PERINGATAN.
            Gagal mengambil dari BPS juga dicatat sebagai PERINGATAN, tetapi data/masuk/ tetap diproses
            dan sistem tetap dibangun ulang (tidak ada data yang rusak).
 4. MUAT    data gabungan ditulis ke data/bersih/, berkas data/masuk/ dipindah ke data/masuk/arsip/.
 5. BANGUN ULANG seluruh sistem (jalankan_semua.py): database, query, model, evaluasi ulang,
            preskriptif, dasbor. Juga saat pemuatan dihentikan (dari data/bersih/ yang lama), supaya dasbor
            tetap menampilkan status terakhir.
 6. LOG     satu baris di log/pembaruan.csv dan log/pembaruan.md; status terakhir di log/status-terakhir.txt;
            lalu data dasbor dibangun sekali lagi supaya baris log ini ikut tampil.

Pilihan:  --tanpa-unduh  tidak mengambil dari BPS (hanya data/masuk/), untuk uji tanpa internet.
          --md           hanya menulis ulang log/pembaruan.md dari log/pembaruan.csv (setelah kolom tindakan diisi).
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
WEBAPI = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/3300/var/{var}/th/{th}/key/{kunci}/"
BATAS_KOSONG = 0.02          # nilai kosong paling banyak 2% dari baris yang masuk

# tabel → (berkas di data/bersih, kolom nilai, halaman BPS, peta turvar BPS → kolom)
TABEL = {
    "kemiskinan": dict(
        berkas=CSV["stg_kemiskinan"], nilai=["garis_kemiskinan", "jumlah_miskin_ribu", "p0"], nama=True, var=34,
        url="https://jateng.bps.go.id/id/statistics-table/2/MzQjMg==/kemiskinan-menurut-kabupaten-kota-di-provinsi-jawa-tengah.html",
        turvar={"49": "garis_kemiskinan", "50": "jumlah_miskin_ribu", "55": "p0"}),
    "tpt": dict(
        berkas=CSV["stg_tpt"], nilai=["tpt"], nama=False, var=64,
        url="https://jateng.bps.go.id/id/statistics-table/2/NjQjMg==/tingkat-pengangguran-terbuka--tpt--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html",
        turvar={"0": "tpt"}),
    "rls": dict(
        berkas=CSV["stg_rls"], nilai=["rls"], nama=False, var=2414,
        url="https://jateng.bps.go.id/id/statistics-table/2/MjQxNCMy/-indikator-strategis---ipm--rata-rata-lama-sekolah--menurut-kabupaten-kota-di-provinsi-jawa-tengah.html",
        turvar={"0": "rls"}),
}
# pemeriksaan di sql/mutu.sql yang menghentikan pemuatan bila temuannya bertambah
CEK_HENTI = {"1": "baris ganda", "3": "nilai di luar rentang", "4": "ejaan nama berbeda",
             "6": "kode tanpa pasangan", "9": "lonjakan P0 > 3 poin"}


# ------------------------------------------------------------------ 1. ambil
def baca_url(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8")


def isi_ke_baris(isi, turvar_kolom, nama_lama):
    """Ubah struktur tabel dinamis BPS (var, vervar, turvar, tahun, turtahun, datacontent) menjadi baris CSV.
    Kunci datacontent = kode wilayah + kode variabel + kode turvar + kode tahun + kode turtahun."""
    var, turtahun = isi["var"][0]["val"], isi["turtahun"][0]["val"]
    baris = []
    for vv in isi["vervar"]:
        kode = str(vv["val"])
        for th in isi["tahun"]:
            r = {"tahun": str(int(th["label"])), "kode": kode,
                 "wilayah": nama_lama.get(kode) or re.sub(r"^\d+\s+", "", str(vv["label"])).strip()}
            for tv, kol in turvar_kolom.items():
                v = isi["datacontent"].get(f'{kode}{var}{tv}{th["val"]}{turtahun}')
                r[kol] = None if v in (None, "") else f"{float(v):.2f}"
            baris.append(r)
    return pd.DataFrame(baris)


def ambil_halaman(url):
    """Baca isi tabel dinamis dari HTML halaman BPS (data Next.js di self.__next_f)."""
    html = baca_url(url)
    potong = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.S)
    teks = "".join(json.loads('"' + p + '"') for p in potong)
    i = teks.find('"datacontent":')
    if i < 0:
        raise ValueError("bagian datacontent tidak ditemukan (halaman pemeriksaan bot atau struktur situs berubah)")
    dec = json.JSONDecoder()
    isi = {"datacontent": dec.raw_decode(teks, i + len('"datacontent":'))[0]}
    for k in ["var", "vervar", "turvar", "tahun", "turtahun"]:
        j = teks.rfind(f'"{k}":', 0, i)
        isi[k] = dec.raw_decode(teks, j + len(k) + 3)[0]
    m = re.search(r'"last_update":"([^"]+)"', teks)
    return [isi], (m.group(1)[:10] if m else "?"), "halaman"


def ambil_webapi(var, tahun_list, kunci):
    """WebAPI resmi BPS: satu permintaan per tahun; tahun yang belum dirilis dilewati."""
    hasil = []
    for t in tahun_list:
        try:
            isi = json.loads(baca_url(WEBAPI.format(var=var, th=t - 1900, kunci=kunci)))
        except Exception as e:  # jangan pernah menampilkan kunci di log
            raise RuntimeError(str(e).replace(kunci, "***")) from None
        if isi.get("data-availability") == "available" and isi.get("datacontent"):
            hasil.append(isi)
        elif isi.get("status") not in (None, "OK"):
            raise RuntimeError(f"WebAPI BPS: {str(isi.get('message', isi.get('status')))[:120]}")
    return hasil, "WebAPI", "WebAPI"


def kandidat_bps(nama, cfg, lama):
    kunci = os.environ.get("BPS_KUNCI_API", "").strip()
    nama_lama = dict(zip(lama.kode.str.strip(), lama.wilayah.str.strip())) if cfg["nama"] else {}
    if kunci:
        t_akhir = int(lama.tahun.astype(int).max())
        isi_list, ket, jalur = ambil_webapi(cfg["var"], [t_akhir, t_akhir + 1], kunci)
    else:
        isi_list, ket, jalur = ambil_halaman(cfg["url"])
    if not isi_list:
        raise RuntimeError("tidak ada tahun yang tersedia")
    out = pd.concat([isi_ke_baris(i, cfg["turvar"], nama_lama) for i in isi_list], ignore_index=True)
    if not cfg["nama"]:
        out = out.drop(columns="wilayah")
    th = ",".join(sorted(out.tahun.unique()))
    return out, f"{nama} {th} ({jalur}{', diperbarui BPS ' + ket if jalur == 'halaman' else ''})"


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
    tulis_md(df)
    (LOG / "status-terakhir.txt").write_text(baris["status"] + "\n", encoding="utf-8")


def tulis_md(df=None):
    """log/pembaruan.md dari log/pembaruan.csv. Jalankan ulang (python etl/perbarui.py --md) setelah
    penanggung jawab data mengisi kolom tindakan di CSV."""
    if df is None:
        df = pd.read_csv(LOG / "pembaruan.csv", dtype=str, keep_default_na=False)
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


def mae_terbaru():
    f = AKAR / "model" / "evaluasi-ulang.csv"
    if not f.exists():
        return "–", "–"
    e = pd.read_csv(f).iloc[-1]
    fm = lambda x: f"{x:.3f}".replace(".", ",")
    return f"{fm(e.mae_aktif)} ({e.model_aktif}, {int(e.tahun_target)})", fm(e.mae_naif)


def bangun_ulang(semua=True):
    langkah = [AKAR / "jalankan_semua.py"] if semua else [AKAR / "analisis" / "bangun_data.py", AKAR / "analisis" / "rakit_html.py"]
    for f in langkah:
        subprocess.run([sys.executable, str(f)], cwd=AKAR, check=True)


def pemicu():
    ev = os.environ.get("GITHUB_EVENT_NAME")
    return {"schedule": "jadwal (Actions)", "workflow_dispatch": "manual (Actions)"}.get(ev, ev or "manual (lokal)")


# ------------------------------------------------------------------ utama
def main(argv):
    if "--md" in argv:              # hanya tulis ulang log/pembaruan.md dari CSV
        tulis_md()
        return
    unduh = "--tanpa-unduh" not in argv
    waktu = datetime.now(WIB).strftime("%Y-%m-%d %H.%M")
    sumber, masalah, berkas_masuk, sumber_gagal = [], [], [], []
    lama, gab = {}, {}
    n_baru = n_ubah = 0
    tahun_baru = {}

    for nama, cfg in TABEL.items():
        lama[nama] = pd.read_csv(cfg["berkas"], dtype=str, keep_default_na=False)
        kand = []
        if unduh:
            try:
                k, ket = kandidat_bps(nama, cfg, lama[nama])
                kand.append(k)
                sumber.append(ket)
            except Exception as e:  # situs tidak bisa dibaca: catat, tetap proses data/masuk
                sumber_gagal.append(f"{nama} ({type(e).__name__}: {str(e)[:80]})")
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
        if sumber_gagal:
            baris["status"] += " Juga gagal mengambil tabel BPS: " + "; ".join(sumber_gagal) + "."
        bangun_ulang()                      # dari data/bersih/ yang lama (tidak diubah)
        baris["mae_model_aktif"], baris["mae_naif"] = mae_terbaru()
        tulis_log(baris)
        bangun_ulang(semua=False)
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
    bangun_ulang()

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
    if sumber_gagal:
        ket = ("PERINGATAN: gagal mengambil tabel BPS " + "; ".join(sumber_gagal) + ". "
               + ("Bila 403 dari server GitHub: situs BPS menolak akses otomatis; isi secret BPS_KUNCI_API untuk "
                  "memakai WebAPI resmi. " if not os.environ.get("BPS_KUNCI_API") else "") + "Sisanya: " + ket)
    baris["status"] = ket
    tulis_log(baris)
    bangun_ulang(semua=False)
    print(ket)


if __name__ == "__main__":
    main(sys.argv[1:])
